import { NavLink } from "react-router-dom";
import type { ReactNode } from "react";

export function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="shell">
      <header className="topbar">
        <NavLink to="/" className="brand" end>
          <span className="brand-kicker">Open floor</span>
          <span className="brand-name">Debate Partner</span>
        </NavLink>
        <nav className="nav">
          <NavLink to="/" end>
            New debate
          </NavLink>
          <NavLink to="/profile">Profile</NavLink>
        </nav>
      </header>
      <main className="main">{children}</main>
    </div>
  );
}
