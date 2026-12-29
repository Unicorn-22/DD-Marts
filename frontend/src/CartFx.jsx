import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { AnimatePresence, motion, useAnimate, useReducedMotion } from "motion/react";
import { EASE } from "./tokens";

const Ctx = createContext(null);
export const useCartFx = () => useContext(Ctx);

/* Visual feedback only. Your cart state and API calls stay as they are. */
export function CartFxProvider({ children }) {
  const targets = useRef(new Set()); // desktop and mobile cart icons
  const [flights, setFlights] = useState([]);
  const [toast, setToast] = useState(null);
  const reduce = useReducedMotion();
  const nextId = useRef(0);

  const register = useCallback((el) => {
    targets.current.add(el);
    return () => targets.current.delete(el);
  }, []);

  const addWithFx = useCallback(async (imgEl, name, action) => {
    // Measure before the request, in case the card re-renders meanwhile.
    const from = imgEl?.getBoundingClientRect();
    const src = imgEl?.currentSrc || imgEl?.src;
    const result = await action(); // a thrown error reaches your own handler
    if (result === false) return result;

    const id = ++nextId.current;
    const to = [...targets.current]
      .map((el) => el.getBoundingClientRect())
      .find((r) => r.width > 0);
    if (!reduce && from && src && to) setFlights((f) => [...f, { id, src, from, to }]);
    setToast({ id, name });
    return result;
  }, [reduce]);

  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => setToast(null), 2600);
    return () => clearTimeout(t);
  }, [toast]);

  const value = useMemo(() => ({ addWithFx, register }), [addWithFx, register]);

  return (
    <Ctx.Provider value={value}>
      {children}
      {createPortal(
        <>
          {flights.map(({ id, src, from, to }) => {
            const dx = to.left + to.width / 2 - (from.left + from.width / 2);
            const dy = to.top + to.height / 2 - (from.top + from.height / 2);
            return (
              <motion.img
                key={id}
                src={src}
                alt=""
                className="dd-flight"
                style={{ left: from.left, top: from.top, width: from.width, height: from.height }}
                initial={{ x: 0, y: 0, scale: 1, opacity: 1 }}
                animate={{ x: dx, y: [0, Math.min(0, dy) - 70, dy], scale: 0.08, opacity: 0.4 }}
                transition={{ duration: 0.85, ease: EASE, y: { duration: 0.85, ease: "easeInOut" } }}
                onAnimationComplete={() => setFlights((f) => f.filter((i) => i.id !== id))}
              />
            );
          })}
          <div className="dd-toast-slot" role="status" aria-live="polite">
            <AnimatePresence mode="wait">
              {toast && (
                <motion.div
                  key={toast.id}
                  className="dd-toast"
                  initial={{ opacity: 0, y: 16 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 8 }}
                  transition={{ duration: 0.35, ease: EASE }}
                >
                  {toast.name} added to cart
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </>,
        document.body
      )}
    </Ctx.Provider>
  );
}

/* Wrap your existing cart icon + badge. It pulses once when the count rises. */
export function CartTarget({ count, children }) {
  const { register } = useCartFx();
  const [scope, animate] = useAnimate();
  const prev = useRef(count);
  const reduce = useReducedMotion();

  useEffect(() => register(scope.current), [register, scope]);
  useEffect(() => {
    if (count > prev.current && !reduce) {
      animate(scope.current, { scale: [1, 1.18, 1] }, { duration: 0.5, delay: 0.6 });
    }
    prev.current = count;
  }, [count, reduce, animate, scope]);

  return <span ref={scope} style={{ display: "inline-flex" }}>{children}</span>;
}