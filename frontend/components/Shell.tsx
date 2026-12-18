"use client";
import { useState, useEffect, createContext, useCallback } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Archive,
  Sun,
  Moon,
  Monitor,
  ChevronDown,
  WifiOff,
} from "lucide-react";
import { read } from "../lib/api";
import type { Meta } from "../lib/types";
export const Runtime = createContext<{
  meta?: Meta | null;
  refresh: () => void;
}>({ refresh: () => {} });
export default function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const [meta, set] = useState<Meta | null>();
  const refresh = useCallback(() => {
    read<Meta>("meta")
      .then(set)
      .catch(() => set(null));
  }, []);
  useEffect(() => {
    refresh();
    const timer = setInterval(refresh, 30000);
    return () => clearInterval(timer);
  }, [refresh]);
  return (
    <Runtime.Provider value={{ meta, refresh }}>
      <header>
        <div className="bar">
          <Link className="brand" href="/">
            <Archive size={25} /> ChronoVerity
          </Link>
          <nav>
            {[
              ["/", "Ask"],
              ["/knowledge", "Knowledge base"],
              ["/evaluation", "Evaluation"],
              ["/about", "About"],
            ].map(([href, label]) => (
              <Link
                href={href}
                key={href}
                aria-current={
                  path === href || path.startsWith(href + "/")
                    ? "page"
                    : undefined
                }
              >
                {label}
              </Link>
            ))}
          </nav>
          <div className="controls">
            <button popoverTarget="service" onClick={refresh} className="api">
              <i className={meta ? "online" : ""} /> API{" "}
              <ChevronDown size={13} />
            </button>
            <div id="service" popover="auto">
              <b>
                API {meta ? "online" : meta === null ? "offline" : "connecting"}
              </b>
              {meta && (
                <dl>
                  {Object.entries({
                    Version: meta.version,
                    "Status mode": meta.status_mode,
                    Classifier: meta.classifier_loaded
                      ? "Loaded"
                      : "Not loaded",
                    Provider: meta.llm_provider,
                    Model: meta.llm_model,
                  }).map(([k, v]) => (
                    <div key={k}>
                      <dt>{k}</dt>
                      <dd>{v}</dd>
                    </div>
                  ))}
                </dl>
              )}
            </div>
            <button
              aria-label="Choose theme"
              popoverTarget="theme"
              className="themeButton"
            >
              <Sun className="day" size={19} />
              <Moon className="night" size={19} />
            </button>
            <div id="theme" popover="auto">
              {(
                [
                  ["Light", Sun],
                  ["Dark", Moon],
                  ["System", Monitor],
                ] as const
              ).map(([name, Icon]) => (
                <button
                  key={name}
                  onClick={() => {
                    const t = name.toLowerCase();
                    document.documentElement.dataset.theme = t;
                    document.getElementById("theme")?.hidePopover();
                    try {
                      localStorage.setItem("theme", t);
                    } catch {}
                  }}
                >
                  <Icon size={16} />
                  {name}
                </button>
              ))}
            </div>
          </div>
        </div>
      </header>
      {meta === null && (
        <div role="alert" className="offline">
          <WifiOff size={17} /> The archive is offline. Start the backend with{" "}
          <code>make dev-backend</code>.
        </div>
      )}
      {children}
    </Runtime.Provider>
  );
}
