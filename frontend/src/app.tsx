import { Moon, Sun } from "lucide-react";
import { Component, type ReactNode, useEffect, useRef, useState } from "react";
import { api, type Restaurant, type Tier } from "@/api/client";
import { Empty, Problem, Waiting } from "@/components/feedback";
import { parse, type Route, to, useHash } from "@/lib/router";
import { SessionProvider, useSession } from "@/lib/session";
import { useTheme } from "@/lib/theme";
import { useRequest } from "@/lib/use-request";
import { About } from "@/screens/about";
import { Compare } from "@/screens/compare";
import { Home } from "@/screens/home";
import { Menu } from "@/screens/menu";
import { Profile } from "@/screens/profile";
import { RestaurantScreen } from "@/screens/restaurant";
import { Restaurants } from "@/screens/restaurants";
import { Result } from "@/screens/result";
import { WhatIfScreen } from "@/screens/what-if";

export function App() {
  const route = parse(useHash());
  const { theme, toggle } = useTheme();
  const main = useRef<HTMLElement>(null);
  const address = JSON.stringify(route);
  const before = useRef(address);

  // A new screen starts at its top, and a screen reader starts reading there.
  useEffect(() => {
    if (before.current === address) return;
    before.current = address;
    window.scrollTo(0, 0);
    main.current?.focus({ preventScroll: true });
  }, [address]);

  const Icon = theme === "dark" ? Sun : Moon;
  return (
    <SessionProvider>
      <a
        href="#noi-dung"
        className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:m-3 focus:bg-act focus:px-4 focus:py-3 focus:text-on-act"
        onClick={(event) => {
          event.preventDefault(); // the address after # belongs to the router
          main.current?.focus();
        }}
      >
        Tới nội dung chính
      </a>
      <header className="edge flex items-center justify-between gap-3 py-2">
        <a href={to.home} className="flex min-h-11 items-center gap-2.5 font-show text-lg leading-tight font-medium">
          <svg viewBox="0 0 28 24" className="h-6 w-7 flex-none" aria-hidden="true">
            <path d="M3 7l22 5" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" />
            <path d="M14 10.500l4.500 11.500h-9z" fill="currentColor" />
            <circle cx="20.500" cy="7.500" r="3.200" className="fill-gold" />
          </svg>
          <span>
            Smart Buffet<span className="max-sm:sr-only"> Optimizer</span>
          </span>
        </a>
        <nav aria-label="Chính" className="flex items-center gap-1 sm:gap-4">
          <a href={to.restaurants} className="link px-2">
            Nhà hàng
          </a>
          <button
            type="button"
            onClick={toggle}
            className="grid size-11 place-items-center"
            aria-label={theme === "dark" ? "Dùng nền sáng" : "Dùng nền tối"}
          >
            <Icon aria-hidden="true" className="size-5" />
          </button>
        </nav>
      </header>
      <main id="noi-dung" ref={main} tabIndex={-1} className="min-h-[70dvh] outline-none">
        <Guard key={address}>
          <Screen route={route} />
        </Guard>
      </main>
      <footer className="edge flex flex-wrap items-center justify-between gap-x-8 gap-y-1 border-t border-line py-5 text-sm text-soft">
        <p className="max-w-2xl">
          Kết quả so giá trị nguyên liệu tham chiếu với giá vé. Không khẳng định món nào an toàn
          cho người dị ứng.
        </p>
        <a href={to.about} className="link">
          Cách tính, dữ liệu và nguồn ảnh
        </a>
      </footer>
    </SessionProvider>
  );
}

function Screen({ route }: { route: Route }) {
  const { confirmed } = useSession();
  const shown = "tier" in route && !confirmed ? "profile" : route.screen;
  useEffect(() => {
    document.title = `${TITLES[shown]} | Smart Buffet Optimizer`;
  }, [shown]);
  // The profile gives way to a result at the same address: start that at its top as well.
  const before = useRef(confirmed);
  useEffect(() => {
    if (confirmed && !before.current) {
      window.scrollTo(0, 0);
      document.getElementById("noi-dung")?.focus({ preventScroll: true });
    }
    before.current = confirmed;
  }, [confirmed]);
  switch (route.screen) {
    case "home":
      return <Home />;
    case "about":
      return <About />;
    case "restaurants":
      return <Restaurants />;
    case "missing":
      return (
        <div className="edge py-10">
          <Empty title="Không có trang này" page>
            <a className="link" href={to.restaurants}>
              Xem các nhà hàng
            </a>
          </Empty>
        </div>
      );
    default:
      return <WithRestaurant route={route} />;
  }
}

const TITLES: Record<Route["screen"], string> = {
  home: "Vé buffet này có đáng với bạn không",
  about: "Cách tính và dữ liệu",
  restaurants: "Nhà hàng",
  restaurant: "Chọn vé",
  menu: "Thực đơn",
  profile: "Bạn ăn thế nào",
  result: "Kết quả",
  "what-if": "Thử thay đổi",
  compare: "So sánh hai vé",
  missing: "Không có trang này",
};

export interface RestaurantProps {
  restaurant: Restaurant;
  /** Reads the restaurant again after something was saved. */
  reload: () => void;
}
export interface TicketProps extends RestaurantProps {
  tier: Tier;
  /** False while a saved change is being read again: results of the old menu must not show. */
  settled: boolean;
}

function WithRestaurant({ route }: { route: Extract<Route, { restaurant: string }> }) {
  const id = route.restaurant;
  const { confirmed } = useSession();
  // The scope stays the same, so the screen (and an open form) keeps standing during a reload.
  const [version, setVersion] = useState(0);
  const request = useRequest(`${id} ${version}`, id, (signal) => api.restaurant(id, signal));
  const restaurant = request.data;
  if (!restaurant) {
    return (
      <div className="edge py-6">
        {request.error ? (
          <Problem error={request.error} onRetry={request.retry} />
        ) : (
          <Waiting what="Đang mở nhà hàng…" />
        )}
      </div>
    );
  }
  const props = { restaurant, reload: () => setVersion((n) => n + 1) };
  if (route.screen === "restaurant") return <RestaurantScreen {...props} />;
  if (route.screen === "menu") return <Menu {...props} />;
  const tier = "tier" in route ? restaurant.tiers.find((t) => t.id === route.tier) : undefined;
  if (!tier) {
    return (
      <div className="edge py-10">
        <Empty title="Không tìm thấy vé này" page>
          <a className="link" href={to.restaurant(id)}>
            Chọn vé khác của {restaurant.name}
          </a>
        </Empty>
      </div>
    );
  }
  const ticket = { ...props, tier, settled: !request.updating };
  if (route.screen !== "profile" && !confirmed) return <Profile {...ticket} again />;
  switch (route.screen) {
    case "profile":
      return <Profile {...ticket} />;
    case "result":
      return <Result {...ticket} />;
    case "what-if":
      return <WhatIfScreen {...ticket} />;
    default:
      return <Compare {...ticket} />;
  }
}

class Guard extends Component<{ children: ReactNode }, { failed: boolean }> {
  override state = { failed: false };
  static getDerivedStateFromError = () => ({ failed: true });
  override render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div className="edge py-10">
        <Problem error={null} onRetry={() => window.location.reload()} />
      </div>
    );
  }
}
