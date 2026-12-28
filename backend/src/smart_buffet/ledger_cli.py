"""The price ledger on the command line: `price-ledger import ...`. The app does not use it."""

from __future__ import annotations

import argparse
import os
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path

from smart_buffet.application.ledger_quality import Issue, Level, quality_report
from smart_buffet.application.price_import import PriceImporter
from smart_buffet.application.price_releases import PriceReleases
from smart_buffet.domain.errors import SmartBuffetError
from smart_buffet.domain.price_ledger import (
    Release,
    ReleaseAction,
    ReleaseRules,
    RightsScope,
    RightsStatus,
    TermsFinding,
    Verdict,
)
from smart_buffet.infrastructure.ledger_backup import back_up, refuse_repository, restore, verify
from smart_buffet.infrastructure.ledger_files import read_manifest, read_one_observation
from smart_buffet.infrastructure.sqlite_ledger import SqlitePriceLedger

RIGHTS = {
    "approved": "đã duyệt",
    "restricted": "bị hạn chế",
    "unclear": "chưa rõ",
    "unchecked": "chưa kiểm tra",
}
SHOWN = 10


def default_ledger() -> Path:
    chosen = os.environ.get("SMART_BUFFET_LEDGER")
    return Path(chosen) if chosen else Path.home() / ".smart-buffet" / "price_ledger.sqlite3"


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
        return PriceReleases(self._ledger())

    def _rules(self) -> ReleaseRules:
        o = self._options
        return ReleaseRules(
            as_of=o.as_of,
            min_groups=o.min_owners,
            max_age_days=o.max_age_days,
            assumed_findings=tuple(sorted(set(getattr(o, "simulate", None) or ()))),
            scope=RightsScope.PUBLIC.value if getattr(o, "public", False) else RightsScope.LOCAL,
        )

    # -- Data ----------------------------------------------------------------------------------

    def init(self) -> int:
        refuse_repository(self._path)
        existed = self._path.exists()
        SqlitePriceLedger.create(self._path)
        print(f"{'Đã có' if existed else 'Đã tạo'} sổ giá: {self._path}")
        return 0

    def import_(self) -> int:
        batch = read_manifest(self._options.manifest)
        report = PriceImporter(self._ledger(), _today).run(
            batch, self._options.actor, dry_run=self._options.dry_run
        )
        _print_issues(report.issues)
        if report.errors:
            print(f"\nKHÔNG NHẬP GÌ: có {len(report.errors)} lỗi. Sửa file rồi chạy lại.")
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
        print(f"\n{'CHẠY THỬ, chưa lưu' if report.dry_run else 'ĐÃ NHẬP'}: {added}.")
        if report.unchanged:
            print(f"{report.unchanged} quan sát đã có từ trước, giữ nguyên.")
        return 0

    def check(self) -> int:
        ledger = self._ledger()
        problems = ledger.damage()
        releases = PriceReleases(ledger)
        for release_id in ledger.state().releases:
            try:
                if not releases.reproduces(release_id):
                    problems.append(f"{release_id}: lập lại không cho cùng nội dung")
            except SmartBuffetError as error:
                problems.append(f"{release_id}: {error}")
        for problem in problems[:SHOWN]:
            print(f"- {problem}")
        print("PASS: sổ giá nguyên vẹn." if not problems else f"FAIL: {len(problems)} vấn đề.")
        return 1 if problems else 0

    def report(self) -> int:
        found = quality_report(self._ledger(), self._rules())
        print(f"Quan sát: {found.observations} ({_counts(found.by_role)})")
        print(f"Ngày đọc: {found.oldest or '-'} đến {found.newest or '-'}")
        print(f"Đã đính chính: {found.corrected}. Đã có người đối chiếu: {found.reviewed}.")
        rights = Counter({RIGHTS[k]: n for k, n in found.rights.items()})
        print(f"Nơi bán: {found.sources}; quyền sử dụng: {_counts(rights)}")
        print(f"Chủ sở hữu đã xác nhận: {found.owners_confirmed}/{found.owners}")
        print(f"Quan sát hiệu chỉnh dùng được: {found.passing}")
        print(f"  nếu mọi nguồn đều được duyệt: {found.passing_without_rights}")
        print(f"Quy cách có giá: {found.specs_priced}/{found.specs}")
        print(f"  nếu mọi nguồn đều được duyệt: {found.specs_priced_without_rights}/{found.specs}")
        print(
            f"Món: {found.dishes}; {found.dishes_without_ingredient} chưa gắn nguyên liệu, "
            f"{found.dish_links_unknown}/{found.dish_links} liên kết có quy cách UNKNOWN"
        )
        age = self._options.max_age_days
        print(f"Thời hạn giá: {'chưa cấu hình' if age is None else f'{age} ngày'}")
        _print_counts(
            "\nVì sao không được tính (mỗi dòng một lý do, quyền sau cùng):", found.reasons
        )
        _print_counts("\nĐiểm yếu của dữ liệu:", found.issues)
        for code in ("conflict", "outlier", "duplicate", "other_host"):
            for issue in found.examples.get(code, []):
                print(f"  {issue.where}: {issue.message}")
        for leak in found.leaks:
            print(f"RÒ RỈ: {leak}")
        return 0

    def trace(self) -> int:
        found = self._releases().trace(self._options.spec, self._rules(), self._options.release)
        print(f"{found.spec_id}: {found.label}")
        if found.dishes:
            print(f"Món dùng: {', '.join(found.dishes)}")
        if found.price:
            p = found.price
            print(f"Giá: {_money(p.price_per_kg)} VND/kg. {p.note}".rstrip())
            print(
                f"Từ {p.observations} quan sát, {p.groups} chủ ({p.confirmed_groups} đã xác nhận)"
            )
        for line in found.lines:
            row = line.observation
            shown = row.conversion if line.price_visible else "giá kiểm chứng, chưa mở"
            print(f"\n{'[TÍNH]' if line.counted else '[KHÔNG]'} {row.id} | {line.seller} | {shown}")
            print(
                f"  {row.product_name} | {row.area} | đọc {row.observed_date} | {row.read_method}"
            )
            print(f"  {row.source_url} | quyền: {RIGHTS[line.rights]} | chủ: {line.owner.status}")
            if line.reasons:
                print(f"  Lý do: {'; '.join(line.reasons)}")
            if line.replaced_by:
                print(f"  Thay bằng: {line.replaced_by}")
        return 0

    def history(self) -> int:
        for event in self._ledger().events():
            print(f"{event.id:>4} {event.recorded_at} {event.kind} ({event.actor}) {event.note}")
        return 0

    # -- Decisions -----------------------------------------------------------------------------

    def sources(self) -> int:
        state = self._ledger().state()
        for name in state.sources:
            check, owner = state.latest_check(name), state.owner_of(name)
            rights = RIGHTS[state.rights_of(name)[0]]
            finding = check.finding if check else "-"
            print(
                f"{name:<22} {rights:<14} {finding:<11} {owner.id} ({owner.status}, {owner.role})"
            )
        return 0

    def rights(self) -> int:
        o = self._options
        status = RightsStatus.RESTRICTED if o.restrict else RightsStatus.APPROVED
        scope = RightsScope.LOCAL
        if o.restrict:
            scope = RightsScope.NONE
        elif o.public:
            scope = RightsScope.PUBLIC
        self._releases().decide_rights(o.source, status, scope, o.evidence, o.actor)
        print(f"Đã ghi: {len(set(o.source))} nơi bán, {RIGHTS[status]}.")
        return 0

    def owner(self) -> int:
        o = self._options
        group = self._releases().join_owner(o.source, o.id, o.name, o.evidence, o.actor)
        print(f"Đã ghi chủ sở hữu {group.id}, thuộc tập {group.role}.")
        return 0

    def sample(self) -> int:
        for row in self._releases().sample(self._options.size, self._options.seed):
            print(f"{row.id} | {row.product_name} | {row.price_quote} | {row.source_url}")
        print("\nMở từng trang, rồi ghi kết quả bằng lệnh review.")
        return 0

    def review(self) -> int:
        o = self._options
        self._releases().review(o.observation, Verdict(o.verdict), o.note, o.actor)
        print("Đã ghi kết quả đối chiếu.")
        return 0

    def correct(self) -> int:
        o, ledger = self._options, self._ledger()
        new = read_one_observation(o.file, ledger.state().specs) if o.file else None
        PriceImporter(ledger, _today).correct(o.observation, new, o.reason, o.actor)
        print("Đã ghi. Dòng cũ vẫn còn trong lịch sử nhưng không được tính nữa.")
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
        service, state = PriceReleases(ledger), ledger.state()
        if self._options.id:
            _print_release(ledger.release(self._options.id))
            self._print_blockers(service.blockers(self._options.id))
            return 0
        for release in state.releases.values():
            print(f"{release.id} | nội dung {release.content_hash[:10]}")
        print(f"Đang phát hành: {service.active() or 'không có'}")
        return 0

    @staticmethod
    def _print_blockers(blockers: list[str]) -> None:
        print("\nPhát hành: " + ("chờ PO duyệt" if not blockers else "BLOCKED"))
        for blocker in blockers:
            print(f"- {blocker}")

    def approve(self) -> int:
        ledger = self._ledger()
        release = ledger.release(self._options.id)
        if len(self._options.content) < 10 or not release.content_hash.startswith(
            self._options.content
        ):
            print("Mã nội dung không khớp với bản giá này; hãy xem lại bằng lệnh releases.")
            return 1
        return self._decide(ReleaseAction.APPROVE, "Đã ghi: PO duyệt nội dung này.")

    def publish(self) -> int:
        return self._decide(ReleaseAction.PUBLISH, "Đã phát hành trong sổ. App chưa dùng bản này.")

    def revoke(self) -> int:
        done = self._decide(ReleaseAction.REVOKE, "Đã thu hồi.")
        print(f"Bản có hiệu lực bây giờ: {self._releases().active() or 'không có'}")
        return done

    def _decide(self, action: ReleaseAction, message: str) -> int:
        self._releases().decide(self._options.id, action, self._options.note, self._options.actor)
        print(message)
        return 0

    def lock(self) -> int:
        lock = self._releases().lock(self._options.id, self._options.metrics, self._options.actor)
        print(f"Đã khóa {lock.id}. Chỉ quan sát kiểm chứng ghi sau lúc này mới được dùng.")
        return 0

    def open_lock(self) -> int:
        o = self._options
        shown = self._releases().open_verification(o.id, o.reason, o.actor)
        print(f"Đã mở một lần, có ghi lại. {len(shown)} quan sát:")
        for row in shown:
            print(f"{row.id} | {row.spec_id or 'UNKNOWN'} | {row.conversion}")
        return 0

    # -- Copies --------------------------------------------------------------------------------

    def backup(self) -> int:
        made = back_up(self._path, self._backups)
        print(f"Đã sao lưu và kiểm tra {made.observations} quan sát: {made.path}")
        return 0

    def verify_backup(self) -> int:
        found = verify(self._options.file)
        for problem in found.problems[:SHOWN]:
            print(f"- {problem}")
        print(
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
            print(f"Sổ cũ đã được sao lưu: {kept}")
        print(f"Đã khôi phục: {self._path}")
        return 0


def _counts(counter: Counter[str]) -> str:
    return ", ".join(f"{name} {n}" for name, n in counter.most_common()) or "không có"


def _print_counts(title: str, counter: Counter[str]) -> None:
    if counter:
        print(title)
        for name, n in counter.most_common():
            print(f"  {n:>6}  {name}")


def _print_issues(issues: Sequence[Issue]) -> None:
    errors = [issue for issue in issues if issue.level is Level.ERROR]
    for issue in errors[:SHOWN]:
        print(f"LỖI {issue.where}: {issue.message}")
    if len(errors) > SHOWN:
        print(f"... và {len(errors) - SHOWN} lỗi nữa")
    warnings = [issue for issue in issues if issue.level is Level.WARNING]
    _print_counts("Cảnh báo, vẫn được lưu:", Counter(f"{i.code}" for i in warnings))
    for issue in [i for i in warnings if i.code in ("conflict", "outlier", "duplicate")][:SHOWN]:
        print(f"  {issue.where}: {issue.message}")


def _print_release(release: Release) -> None:
    print(
        f"{release.id}\nNội dung {release.content_hash[:10]}, dữ liệu {release.dataset_hash[:10]}"
    )
    for p in release.prices:
        size = f"{p.groups} chủ, {p.confirmed_groups} xác nhận, {p.observations} quan sát"
        print(f"  {p.spec_id:<8} {_money(p.price_per_kg):>10}  {size}  {p.note}".rstrip())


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
        command.add_argument("--min-owners", type=_positive, help="số chủ đã xác nhận tối thiểu")
        command.add_argument("--max-age-days", type=_positive, help="thời hạn của giá")

    findings = [f.value for f in TermsFinding if f is not TermsFinding.FORBIDS]

    add("init", _Commands.init, "tạo sổ giá mới; không đụng tới sổ đã có")
    c = add("import", _Commands.import_, "nhập các file CSV theo file mô tả")
    c.add_argument("manifest", type=Path)
    c.add_argument("--dry-run", action="store_true", help="chỉ kiểm tra, không lưu")
    add("validate", _Commands.check, "kiểm tra sổ giá có nguyên vẹn không")
    rules(add("report", _Commands.report, "báo cáo chất lượng dữ liệu"))
    c = add("trace", _Commands.trace, "xem một giá được lập từ những quan sát nào")
    c.add_argument("spec")
    c.add_argument("--release", help="theo một bản giá đã lập")
    c.add_argument("--simulate", nargs="+", choices=findings)
    rules(c)
    add("history", _Commands.history, "lịch sử mọi lần ghi")

    add("sources", _Commands.sources, "danh sách nơi bán, quyền và chủ sở hữu")
    c = add("rights", _Commands.rights, "PO duyệt hoặc hạn chế một lô nguồn")
    c.add_argument("source", nargs="+")
    c.add_argument("--evidence", required=True, help="căn cứ")
    c.add_argument("--restrict", action="store_true")
    c.add_argument("--public", action="store_true", help="cả giá tổng hợp công khai")
    c = add("owner", _Commands.owner, "ghi chủ sở hữu đã xác nhận của một hoặc nhiều nơi bán")
    c.add_argument("id")
    c.add_argument("source", nargs="+")
    c.add_argument("--name", default="")
    c.add_argument("--evidence", required=True)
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
    c.add_argument("--simulate", nargs="+", choices=findings, help="mô phỏng, không phát hành được")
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
        return run(_Commands(options))
    except SmartBuffetError as error:
        print(f"Lỗi: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
