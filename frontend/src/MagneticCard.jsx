import { motion, useMotionValue, useReducedMotion, useSpring } from "motion/react";
import { SOFT_SPRING } from "./tokens";

/* Wrap your existing product card. Mouse only; touch screens get a gentle press. */
export default function MagneticCard({ children, tilt = 4, pull = 5 }) {
  const reduce = useReducedMotion();
  const rx = useSpring(useMotionValue(0), SOFT_SPRING);
  const ry = useSpring(useMotionValue(0), SOFT_SPRING);
  const x = useSpring(useMotionValue(0), SOFT_SPRING);
  const y = useSpring(useMotionValue(0), SOFT_SPRING);

  function move(e) {
    if (reduce || e.pointerType !== "mouse") return;
    const el = e.currentTarget;
    const r = el.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width - 0.5;
    const py = (e.clientY - r.top) / r.height - 0.5;
    rx.set(-py * tilt * 2);
    ry.set(px * tilt * 2);
    x.set(px * pull * 2);
    y.set(py * pull * 2);
    el.style.setProperty("--mx", `${px * -10}px`);
    el.style.setProperty("--my", `${py * -10}px`);
    el.style.setProperty("--gx", `${(px + 0.5) * 100}%`);
    el.style.setProperty("--gy", `${(py + 0.5) * 100}%`);
  }

  function leave(e) {
    [rx, ry, x, y].forEach((v) => v.set(0));
    e.currentTarget.style.setProperty("--mx", "0px");
    e.currentTarget.style.setProperty("--my", "0px");
  }

  return (
    <div className="dd-card" onPointerMove={move} onPointerLeave={leave}>
      <motion.div
        className="dd-card-body"
        style={{ x, y, rotateX: rx, rotateY: ry, transformPerspective: 900 }}
        whileTap={{ scale: 0.985 }}
      >
        {children}
        <span className="dd-sheen" aria-hidden="true" />
      </motion.div>
    </div>
  );
}