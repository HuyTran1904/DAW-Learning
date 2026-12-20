import { useLayoutEffect, useRef } from "react";
import { useLocation, useNavigationType } from "react-router-dom";
export function RouteFocus() {
  const { key, pathname, hash } = useLocation(),
    type = useNavigationType();
  const positions = useRef(new Map<string, number>()),
    previous = useRef("");
  useLayoutEffect(() => {
    const changed = previous.current !== pathname;
    previous.current = pathname;
    const y = positions.current.get(key);
    if (hash) document.getElementById(hash.slice(1))?.scrollIntoView();
    else if (type === "POP" && y !== undefined) window.scrollTo(0, y);
    else if (changed && type !== "POP") {
      if (scrollY) window.scrollTo(0, 0);
      document.querySelector("main")?.focus({ preventScroll: true });
    }
    if (typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(() => {
      if (
        y !== undefined &&
        document.documentElement.scrollHeight >= innerHeight + y
      ) {
        window.scrollTo(0, y);
        observer.disconnect();
      }
    });
    if (!hash && type === "POP" && y !== undefined && y > scrollY)
      observer.observe(document.body);
    const remember = () => positions.current.set(key, scrollY);
    remember();
    window.addEventListener("scroll", remember);
    return () => {
      observer.disconnect();
      window.removeEventListener("scroll", remember);
    };
  }, [key, pathname, hash, type]);
  return null;
}
