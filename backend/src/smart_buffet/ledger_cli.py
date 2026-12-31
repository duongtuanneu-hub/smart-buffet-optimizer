"""The price ledger on the command line: `price-ledger import ...`. The app does not use it."""

from __future__ import annotations

import argparse
import os
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path
from typing import TextIO

from smart_buffet.modules.price_ledger.ledger_backup import (
    back_up,
    refuse_repository,
    restore,
    verify,
)
from smart_buffet.modules.price_ledger.ledger_files import (
    UNPRINTABLE,
    read_manifest,
    read_one_observation,
)
from smart_buffet.modules.price_ledger.ledger_quality import Issue, Level, quality_report
from smart_buffet.modules.price_ledger.models import (
    POLICY,
    OwnerBasis,
    OwnerGroup,
    Release,
    ReleaseAction,
    ReleaseRules,
    RightsBasis,
    RightsScope,
    RightsStatus,
    TermsFinding,
    Verdict,
)
from smart_buffet.modules.price_ledger.price_import import PriceImporter, Settled
from smart_buffet.modules.price_ledger.price_releases import PriceReleases
from smart_buffet.modules.price_ledger.repository import SqlitePriceLedger
from smart_buffet.shared.errors import (
    ConflictError,
    SmartBuffetError,
    StorageBusyError,
    StorageError,
    ValidationError,
)

RIGHTS = {
    "approved": "đã duyệt",
    "restricted": "bị hạn chế",
    "unclear": "chưa rõ",
    "unchecked": "chưa kiểm tra",
}
SCOPES = {RightsScope.LOCAL.value: "chỉ dùng trên máy này", RightsScope.PUBLIC.value: "công khai"}
SHOWN = 10


def default_ledger() -> Path:
    chosen = os.environ.get("SMART_BUFFET_LEDGER")
    return Path(chosen) if chosen else Path.home() / ".smart-buffet" / "price_ledger.sqlite3"


def _say(text: str = "", file: TextIO | None = None) -> None:
    """One line. What a file or an old ledger holds may not steer the terminal or look like a line
    of its own, so it is spelled out; only a blank line in front is meant."""
    if text.startswith("\n"):
        print(file=file)
        text = text[1:]
    print(
        "".join(c if c.isprintable() or c == "\u00a0" else ascii(c)[1:-1] for c in text), file=file
    )


def _today() -> str:
    return date.today().isoformat()


def _money(value: float | None) -> str:
    return "không có" if value is None else f"{value:,.0f}".replace(",", ".")


class _Commands:
    def __init__(self, options: argparse.Namespace) -> None:
        self._options = options
        self._path: Path = options.ledger or default_ledger()
        self._backups: Path = options.backups or self._path.parent / "backups"

    def _ledger(self) -> SqlitePriceLedger:
        refuse_repository(self._path)
        return SqlitePriceLedger.open(self._path)

    def _releases(self) -> PriceReleases:
        return PriceReleases(self._ledger(), _today)

    def _rules(self) -> ReleaseRules:
        o = self._options
        return ReleaseRules(
            as_of=o.as_of,
            min_groups=o.min_owners,
            max_age_days=o.max_age_days,
            assumed_findings=tuple(sorted(set(getattr(o, "simulate", None) or ()))),
            scope=RightsScope.PUBLIC.value if getattr(o, "public", False) else RightsScope.LOCAL,
            with_promo=getattr(o, "with_promo", False),
            assumed_owners=getattr(o, "assume_owners", False),
        )

    # -- Data ----------------------------------------------------------------------------------

    def init(self) -> int:
        refuse_repository(self._path)
        existed = self._path.exists()
        SqlitePriceLedger.create(self._path)
        _say(f"{'Đã có' if existed else 'Đã tạo'} sổ giá: {self._path}")
        return 0

    def import_(self) -> int:
        batch = read_manifest(self._options.manifest)
        report = PriceImporter(self._ledger(), _today).run(
            batch, self._options.actor, dry_run=self._options.dry_run
        )
        _print_issues(report.issues)
        if report.errors:
            _say(f"\nKHÔNG NHẬP GÌ: có {len(report.errors)} lỗi. Sửa file rồi chạy lại.")
            return 1
        names = {
            "ingredients": "nguyên liệu",
            "specs": "quy cách",
            "restaurants": "nhà hàng",
            "dishes": "món",
            "dish_ingredients": "liên kết món",
            "groups": "chủ sở hữu tạm",
            "sources": "nơi bán",
            "checks": "lần kiểm tra điều khoản",
            "observations": "quan sát",
        }
        added = ", ".join(f"{n} {names[k]}" for k, n in report.added.items()) or "không có gì mới"
        _say(f"\n{'CHẠY THỬ, chưa lưu' if report.dry_run else 'ĐÃ NHẬP'}: {added}.")
        if report.unchanged:
            _say(f"{report.unchanged} quan sát đã có từ trước, giữ nguyên.")
        return 0

    def check(self) -> int:
        refuse_repository(self._path)
        problems = []
        try:
            ledger = self._ledger()
            problems = ledger.damage()
            releases = PriceReleases(ledger, _today)
            # Working prices out again from damaged rows would say nothing new.
            for release_id in () if problems else ledger.state().releases:
                try:
                    if not releases.reproduces(release_id):
                        problems.append(f"{release_id}: lập lại không cho cùng nội dung")
                except ConflictError as error:
                    problems.append(f"{release_id}: {error}")
        except StorageBusyError:
            raise
        except StorageError as error:  # a verdict on the ledger, not a mistake of the caller
            problems.append(str(error))
        for problem in problems[:SHOWN]:
            _say(f"- {problem}")
        _say("PASS: sổ giá nguyên vẹn." if not problems else f"FAIL: {len(problems)} vấn đề.")
        return 1 if problems else 0

    def report(self) -> int:
        rules, recheck = self._rules(), self._options.recheck_days
        found = quality_report(self._ledger(), rules, recheck)
        _say(f"Quan sát: {found.observations} ({_counts(found.by_role)})")
        _say(f"Ngày đọc: {found.oldest or '-'} đến {found.newest or '-'}")
        _say(f"Đã đính chính: {found.corrected}. Đã có người đối chiếu: {found.reviewed}.")
        rights = Counter({RIGHTS[k]: n for k, n in found.rights.items()})
        _say(f"Nơi bán: {found.sources}; quyền sử dụng: {_counts(rights)}")
        settled = "GIẢ ĐỊNH mọi nguồn được duyệt và mỗi nơi bán là một chủ đã xác minh"
        _say(f"Chủ sở hữu đã xác minh: {found.owners_verified}/{found.owners}")
        for names in found.same_owner:
            _say(f"  Cùng một chủ, chỉ tính là một; hãy gộp nơi bán vào một mã mới: {names}")
        _say(f"Quan sát hiệu chỉnh dùng được: {found.passing}")
        _say(f"  {settled}: {found.passing_if_settled}")
        _say(f"Quy cách có giá, từ {rules.min_groups} chủ: {found.specs_priced}/{found.specs}")
        _say(f"  {settled}: {found.specs_if_settled}/{found.specs}")
        _say(
            f"Món: {found.dishes}; {found.dishes_without_ingredient} chưa gắn nguyên liệu, "
            f"{found.dish_links_unknown}/{found.dish_links} liên kết có quy cách UNKNOWN"
        )
        _say(f"Thời hạn giá: {rules.max_age_days} ngày; đọc lại từ ngày thứ {recheck}")
        due = ", ".join(f"{name} ({age} ngày)" for name, age in found.due[:SHOWN])
        _say(f"Cần đọc lại: {len(found.due)}{': ' + due if due else ''}")
        short = sorted((n, name) for name, n in found.owners_if_settled.items())
        few = [f"{name} {n}" for n, name in short if n < (rules.min_groups or 1)]
        _say(f"Số nơi bán có giá đạt, các quy cách còn thiếu: {', '.join(few) or 'không có'}")
        _print_counts(
            "\nVì sao không được tính (mỗi dòng một lý do, quyền và chủ sau cùng):", found.reasons
        )
        _print_counts("\nĐiểm yếu của dữ liệu:", found.issues)
        about_prices = "conflict", "same_page", "outlier", "duplicate"
        for code in ("once_one_owner", "other_host", "site_unknown", *about_prices):
            for issue in found.examples.get(code, []):
                _say(f"  {issue.where}: {issue.message}")
        for leak in found.leaks:
            _say(f"RÒ RỈ, chặn phát hành và mở tập kiểm chứng: {leak}")
        for leak in found.past_leaks:
            _say(f"Đã xử lý: {leak}")
        return 0

    def trace(self) -> int:
        found = self._releases().trace(self._options.spec, self._rules(), self._options.release)
        _say(f"{found.spec_id}: {found.label}")
        if found.dishes:
            _say(f"Món dùng: {', '.join(found.dishes)}")
        if found.price:
            p = found.price
            _say(f"Giá: {_money(p.price_per_kg)} VND/kg. {p.note}".rstrip())
            _say(f"Từ {p.observations} quan sát, {p.groups} chủ ({p.confirmed_groups} đã xác minh)")
        for line in found.lines:
            row = line.observation
            shown = row.conversion if line.price_visible else "giá kiểm chứng, chưa mở"
            _say(f"\n{'[TÍNH]' if line.counted else '[KHÔNG]'} {row.id} | {line.seller} | {shown}")
            _say(f"  {row.product_name} | {row.area} | đọc {row.observed_date} | {row.read_method}")
            if line.price_visible and row.price_quote:
                posted = f" (đăng {row.posted_date})" if row.posted_date else ""
                _say(f"  Trang ghi: {row.price_quote}{posted}")
            basis = f" ({line.rights_evidence})" if line.rights_evidence else ""
            _say(f"  {row.source_url} | quyền: {RIGHTS[line.rights]}{basis}")
            _say(f"  Chủ: {line.owner.id} ({_verified(line.owner)}, {line.owner.role})")
            if line.reasons:
                _say(f"  Lý do: {'; '.join(line.reasons)}")
            if line.replaced_by:
                _say(f"  Thay bằng: {line.replaced_by}")
        return 0

    def history(self) -> int:
        for event in self._ledger().events():
            _say(f"{event.id:>4} {event.recorded_at} {event.kind} ({event.actor}) {event.note}")
        return 0

    # -- Decisions -----------------------------------------------------------------------------

    def sources(self) -> int:
        state = self._ledger().state()
        for name in state.sources:
            check, owner = state.latest_check(name), state.owner_of(name)
            rights = RIGHTS[state.rights_of(name)[0]]
            finding = check.finding if check else "-"
            who = f"{owner.id} ({_verified(owner)}, {owner.role})"
            _say(f"{name:<22} {rights:<14} {finding:<11} {who}")
        return 0

    def rights(self) -> int:
        o = self._options
        status = RightsStatus.RESTRICTED if o.restrict else RightsStatus.APPROVED
        scope = RightsScope.LOCAL
        if o.restrict:
            scope = RightsScope.NONE
        elif o.public:
            scope = RightsScope.PUBLIC
        self._releases().decide_rights(
            o.source,
            status,
            scope,
            o.evidence,
            o.actor,
            basis=RightsBasis(o.basis or ""),
            despite_terms=o.despite_terms,
        )
        _say(f"Đã ghi: {len(set(o.source))} nơi bán, {RIGHTS[status]}.")
        return 0

    def owner(self) -> int:
        o = self._options
        group = self._releases().join_owner(
            o.source, o.id, o.name, o.evidence, o.actor, basis=OwnerBasis(o.verified_by)
        )
        _say(f"Đã ghi chủ sở hữu {group.id}, thuộc tập {group.role}.")
        return 0

    def sample(self) -> int:
        for row in self._releases().sample(self._options.size, self._options.seed):
            _say(f"{row.id} | {row.product_name} | {row.price_quote} | {row.source_url}")
        _say("\nMở từng trang, rồi ghi kết quả bằng lệnh review.")
        return 0

    def review(self) -> int:
        o = self._options
        done = self._releases().review(o.observation, Verdict(o.verdict), o.note, o.actor)
        _say("Đã ghi kết quả đối chiếu.")
        _print_twins(done, "Cũng ghi cho")
        return 0

    def correct(self) -> int:
        o, ledger = self._options, self._ledger()
        state = ledger.state()
        new = read_one_observation(o.file, state.specs, state.ingredients) if o.file else None
        done = PriceImporter(ledger, _today).correct(o.observation, new, o.reason, o.actor)
        _say("Đã ghi. Dòng cũ vẫn còn trong lịch sử nhưng không được tính nữa.")
        _print_twins(done, "Cũng rút")
        return 0

    # -- Releases ------------------------------------------------------------------------------

    def draft(self) -> int:
        releases = self._releases()
        release = releases.build(self._rules(), self._options.actor)
        _print_release(release)
        self._print_blockers(releases.blockers(release.id))
        return 0

    def releases(self) -> int:
        ledger = self._ledger()
        service, state = PriceReleases(ledger, _today), ledger.state()
        if self._options.id:
            _print_release(ledger.release(self._options.id))
            self._print_blockers(service.blockers(self._options.id))
            return 0
        for release in state.releases.values():
            _say(f"{release.id} | nội dung {release.content_hash[:10]}")
        self._print_in_force(service)
        return 0

    @staticmethod
    def _print_in_force(service: PriceReleases) -> None:
        found = service.active()
        scope = f" ({SCOPES[found.scope]})" if found.release_id else ""
        _say(f"Bản đang có hiệu lực: {found.release_id or 'không có'}{scope}")
        if found.release_id and found.due:
            _say(f"Cần đọc lại {len(found.due)} giá rồi lập bản mới trước khi bản này hết hạn.")
        if found.published and not found.release_id:
            _say(f"{found.published} đã phát hành nhưng KHÔNG dùng được nữa:")
        elif found.problems:
            _say("Cần xem lại:")
        for problem in found.problems:
            _say(f"- {problem}")

    @staticmethod
    def _print_blockers(blockers: list[str]) -> None:
        _say("\nPhát hành: " + ("chờ PO duyệt" if not blockers else "BLOCKED"))
        for blocker in blockers:
            _say(f"- {blocker}")

    def approve(self) -> int:
        ledger = self._ledger()
        release = ledger.release(self._options.id)
        if len(self._options.content) < 10 or not release.content_hash.startswith(
            self._options.content
        ):
            _say("Mã nội dung không khớp với bản giá này; hãy xem lại bằng lệnh releases.")
            return 1
        return self._decide(ReleaseAction.APPROVE, "Đã ghi: PO duyệt nội dung này.")

    def publish(self) -> int:
        return self._decide(ReleaseAction.PUBLISH, "Đã phát hành trong sổ. App chưa dùng bản này.")

    def revoke(self) -> int:
        done = self._decide(ReleaseAction.REVOKE, "Đã thu hồi.")
        self._print_in_force(self._releases())
        return done

    def _decide(self, action: ReleaseAction, message: str) -> int:
        self._releases().decide(self._options.id, action, self._options.note, self._options.actor)
        _say(message)
        return 0

    def lock(self) -> int:
        lock = self._releases().lock(self._options.id, self._options.metrics, self._options.actor)
        _say(f"Đã khóa {lock.id}. Chỉ quan sát kiểm chứng ghi sau lúc này mới được dùng.")
        return 0

    def open_lock(self) -> int:
        o = self._options
        shown = self._releases().open_verification(o.id, o.reason, o.actor)
        _say(f"Đã mở một lần, có ghi lại. {len(shown)} quan sát:")
        for row in shown:
            _say(f"{row.id} | {row.spec_id or 'UNKNOWN'} | {row.conversion}")
        return 0

    # -- Copies --------------------------------------------------------------------------------

    def backup(self) -> int:
        made = back_up(self._path, self._backups)
        _say(f"Đã sao lưu và kiểm tra {made.observations} quan sát: {made.path}")
        return 0

    def verify_backup(self) -> int:
        found = verify(self._options.file)
        for problem in found.problems[:SHOWN]:
            _say(f"- {problem}")
        _say(
            f"FAIL: {len(found.problems)} vấn đề."
            if found.problems
            else f"PASS: {found.observations} quan sát, {found.events} sự kiện."
        )
        return 1 if found.problems else 0

    def restore(self) -> int:
        kept = restore(
            self._options.file,
            self._path,
            replace=self._options.replace,
            safety_folder=self._backups,
        )
        if kept:
            damaged = ".damaged-" in kept.name
            _say(f"Sổ cũ {'bị hỏng, đã dời sang' if damaged else 'đã được sao lưu'}: {kept}")
        _say(f"Đã khôi phục: {self._path}")
        _say(
            "Những gì ghi sau ngày sao lưu không còn ở đây, kể cả lần thu hồi, hạn chế nguồn và"
            " đính chính. Hãy xem history của sổ cũ và ghi lại."
        )
        self._print_in_force(self._releases())
        return 0


def _verified(owner: OwnerGroup) -> str:
    return f"xác minh bằng {owner.basis}" if owner.verified else "chưa xác minh"


def _counts(counter: Counter[str]) -> str:
    return ", ".join(f"{name} {n}" for name, n in counter.most_common()) or "không có"


def _print_twins(done: Settled, what: str) -> None:
    if done.hidden:  # said of every hidden price, so it gives nothing away
        _say("Giá kiểm chứng chưa mở: nếu có dòng trùng thì chúng không bị ảnh hưởng.")
    if done.copies:
        _say(f"{what} dòng giống hệt: {', '.join(done.copies)}")
    if done.alike:
        _say(f"Dòng cùng giá nhưng ghi khác, hãy xem lại: {', '.join(done.alike)}")


def _print_counts(title: str, counter: Counter[str]) -> None:
    if counter:
        _say(title)
        for name, n in counter.most_common():
            _say(f"  {n:>6}  {name}")


def _print_issues(issues: Sequence[Issue]) -> None:
    errors = [issue for issue in issues if issue.level is Level.ERROR]
    for issue in errors[:SHOWN]:
        _say(f"LỖI {issue.where}: {issue.message}")
    if len(errors) > SHOWN:
        _say(f"... và {len(errors) - SHOWN} lỗi nữa")
    warnings = [issue for issue in issues if issue.level is Level.WARNING]
    _print_counts("Cảnh báo, vẫn được lưu:", Counter(f"{i.code}" for i in warnings))
    told = (
        "other_host",
        "no_host",
        "shared_host",
        "like_rejected",
        "conflict",
        "outlier",
        "duplicate",
    )
    for issue in sorted((i for i in warnings if i.code in told), key=lambda i: told.index(i.code))[
        :SHOWN
    ]:
        _say(f"  {issue.where}: {issue.message}")


def _print_release(release: Release) -> None:
    _say(release.id)
    _say(f"Nội dung {release.content_hash[:10]}, dữ liệu {release.dataset_hash[:10]}")
    for p in release.prices:
        size = f"{p.groups} chủ, {p.confirmed_groups} xác minh, {p.observations} quan sát"
        _say(f"  {p.spec_id:<8} {_money(p.price_per_kg):>10}  {size}  {p.note}".rstrip())


def _positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("phải từ 1 trở lên")
    return value


def _day(text: str) -> str:
    return date.fromisoformat(text).isoformat()


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="price-ledger", description="Sổ quan sát giá trên máy.")
    parser.add_argument("--ledger", type=Path, help="file sổ giá, mặc định ở ~/.smart-buffet")
    parser.add_argument("--backups", type=Path, help="thư mục sao lưu, mặc định cạnh sổ giá")
    parser.add_argument("--actor", default="local", help="tên ghi vào lịch sử, không cần tên thật")
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name: str, run: Callable[[_Commands], int], text: str) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text)
        command.set_defaults(run=run)
        return command

    def rules(command: argparse.ArgumentParser) -> None:
        command.add_argument("--as-of", type=_day, default=_today(), help="ngày tính, 2026-12-31")
        weaker = "yếu hơn thì chỉ để xem, không phát hành được"
        command.add_argument(
            "--min-owners",
            type=_positive,
            default=POLICY.min_groups,
            help=f"số chủ đã xác minh tối thiểu, chính sách {POLICY.min_groups}; {weaker}",
        )
        command.add_argument(
            "--max-age-days",
            type=_positive,
            default=POLICY.max_age_days,
            help=f"thời hạn của giá, chính sách {POLICY.max_age_days}; {weaker}",
        )

    def assumptions(command: argparse.ArgumentParser) -> None:
        text = "mô phỏng, không phát hành được: "
        command.add_argument(
            "--simulate", nargs="+", choices=findings, help=f"{text}coi như đã được duyệt"
        )
        command.add_argument(
            "--assume-owners", action="store_true", help=f"{text}tính cả chủ chưa xác minh"
        )
        command.add_argument(
            "--with-promo", action="store_true", help=f"{text}tính cả giá khuyến mãi"
        )

    findings = [f.value for f in TermsFinding if f is not TermsFinding.FORBIDS]

    add("init", _Commands.init, "tạo sổ giá mới; không đụng tới sổ đã có")
    c = add("import", _Commands.import_, "nhập các file CSV theo file mô tả")
    c.add_argument("manifest", type=Path)
    c.add_argument("--dry-run", action="store_true", help="chỉ kiểm tra, không lưu")
    add("validate", _Commands.check, "kiểm tra sổ giá có nguyên vẹn không")
    c = add("report", _Commands.report, "báo cáo chất lượng dữ liệu")
    c.add_argument(
        "--recheck-days", type=_positive, default=POLICY.recheck_days, help="tuổi cần đọc lại"
    )
    rules(c)
    c = add("trace", _Commands.trace, "xem một giá được lập từ những quan sát nào")
    c.add_argument("spec")
    c.add_argument("--release", help="theo một bản giá đã lập")
    assumptions(c)
    rules(c)
    add("history", _Commands.history, "lịch sử mọi lần ghi")

    add("sources", _Commands.sources, "danh sách nơi bán, quyền và chủ sở hữu")
    c = add("rights", _Commands.rights, "PO duyệt hoặc hạn chế một lô nguồn")
    c.add_argument("source", nargs="+")
    c.add_argument("--evidence", required=True, help="căn cứ")
    how = c.add_mutually_exclusive_group(required=True)
    how.add_argument(
        "--terms",
        dest="basis",
        action="store_const",
        const=RightsBasis.TERMS.value,
        help="duyệt: điều khoản cho phép, trích ở --evidence",
    )
    how.add_argument(
        "--consent",
        dest="basis",
        action="store_const",
        const=RightsBasis.CONSENT.value,
        help="duyệt: nơi bán đồng ý bằng văn bản, ghi ở --evidence",
    )
    how.add_argument("--restrict", action="store_true", help="không cho dùng")
    c.add_argument(
        "--public",
        action="store_true",
        help="cả quyền công khai giá tổng hợp trong sản phẩm thương mại; căn cứ phải nói rõ",
    )
    c.add_argument(
        "--despite-terms",
        action="store_true",
        help="duyệt dù trang cấm, khi đã có văn bản đồng ý ghi ở --evidence",
    )
    c = add("owner", _Commands.owner, "ghi chủ sở hữu đã xác nhận của một hoặc nhiều nơi bán")
    c.add_argument("id")
    c.add_argument("source", nargs="+")
    c.add_argument("--name", default="", help="tên pháp nhân")
    c.add_argument(
        "--verified-by",
        required=True,
        choices=[b.value for b in OwnerBasis if b],
        help="pháp nhân, mã số thuế, hoặc bằng chứng sở hữu khác",
    )
    c.add_argument("--evidence", required=True, help="nội dung và nơi tìm thấy căn cứ")
    c = add("sample", _Commands.sample, "chọn ngẫu nhiên một số dòng để PO đối chiếu")
    c.add_argument("--size", type=_positive, default=10)
    c.add_argument("--seed", type=int, required=True)
    c = add("review", _Commands.review, "ghi kết quả đối chiếu một quan sát")
    c.add_argument("observation")
    c.add_argument("verdict", choices=[v.value for v in Verdict])
    c.add_argument("--note", default="")
    c = add("correct", _Commands.correct, "đính chính hoặc rút lại một quan sát")
    c.add_argument("observation")
    c.add_argument("--file", type=Path, help="CSV một dòng thay thế; bỏ trống là rút lại")
    c.add_argument("--reason", required=True)

    c = add("draft", _Commands.draft, "lập bản giá nháp")
    assumptions(c)
    c.add_argument("--public", action="store_true", help="để công khai, không chỉ dùng trên máy")
    rules(c)
    c = add("releases", _Commands.releases, "danh sách bản giá, hoặc chi tiết một bản")
    c.add_argument("id", nargs="?")
    c = add("approve", _Commands.approve, "PO duyệt đúng nội dung một bản giá")
    c.add_argument("id")
    c.add_argument("--content", required=True, help="10 ký tự đầu của mã nội dung")
    c.add_argument("--note", required=True)
    for name, run, text in (
        ("publish", _Commands.publish, "phát hành bản giá đã duyệt"),
        ("revoke", _Commands.revoke, "thu hồi, bản trước có hiệu lực lại"),
    ):
        c = add(name, run, text)
        c.add_argument("id")
        c.add_argument("--note", required=True)
    c = add("lock", _Commands.lock, "khóa bản giá, quy tắc và chỉ số trước khi thu thập kiểm chứng")
    c.add_argument("id")
    c.add_argument("--metrics", required=True, help='JSON, ví dụ \'{"WAPE": "< 10%%"}\'')
    c = add("open", _Commands.open_lock, "mở tập kiểm chứng một lần duy nhất")
    c.add_argument("id")
    c.add_argument("--reason", required=True)

    add("backup", _Commands.backup, "sao lưu và kiểm tra bản sao")
    c = add("verify-backup", _Commands.verify_backup, "kiểm tra một bản sao lưu")
    c.add_argument("file", type=Path)
    c = add("restore", _Commands.restore, "khôi phục từ bản sao lưu")
    c.add_argument("file", type=Path)
    c.add_argument("--replace", action="store_true", help="thay sổ đang có, sau khi sao lưu nó")
    return parser


def main(arguments: Sequence[str] | None = None) -> int:
    options = _parser().parse_args(arguments)
    run: Callable[[_Commands], int] = options.run
    try:
        for name, value in vars(options).items():
            texts = value if isinstance(value, list) else [value]
            if any(isinstance(text, str) and UNPRINTABLE.search(text) for text in texts):
                raise ValidationError(name, "có ký tự điều khiển hoặc ký tự hỏng")
        return run(_Commands(options))
    except SmartBuffetError as error:
        _say(f"Lỗi: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
