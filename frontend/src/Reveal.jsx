import { useRef } from "react";
import { motion, useReducedMotion, useScroll, useTransform } from "motion/react";
import { EASE } from "./tokens";

const view = { once: true, margin: "0px 0px -8% 0px" };

/* Section or grid item reveal. Pass the list index to stagger a row. */
export function Reveal({ children, index = 0, y = 28, className }) {
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={view}
      transition={{ duration: 0.8, ease: EASE, delay: (index % 4) * 0.09 }}
    >
      {children}
    </motion.div>
  );
}

/* Curtain unveil with scroll parallax, for hero and banner images. */
export function CinematicImage({ src, alt, className = "", strength = 6, ...img }) {
  const ref = useRef(null);
  const reduce = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], [`-${strength}%`, `${strength}%`]);

  return (
    // The outer box is observed: a fully clipped element never counts as "in view".
    <motion.div
      ref={ref}
      className={`dd-cinema ${className}`}
      initial="hidden"
      whileInView="shown"
      viewport={view}
    >
      <motion.div
        className="dd-cinema-mask"
        variants={reduce ? undefined : {
          hidden: { clipPath: "inset(0% 50% 0% 50%)" },
          shown: { clipPath: "inset(0% 0% 0% 0%)" },
        }}
        transition={{ duration: 1.2, ease: EASE }}
      >
        <motion.img
          {...img}
          src={src}
          alt={alt}
          style={reduce ? undefined : { y, scale: 1 + (strength * 2.4) / 100 }}
        />
      </motion.div>
    </motion.div>
  );
}

/* Slow drift for one decorative element per screen. */
export function Float({ children, distance = 8, duration = 7 }) {
  const reduce = useReducedMotion();
  return (
    <motion.div
      animate={reduce ? undefined : { y: [0, -distance, 0] }}
      transition={{ duration, repeat: Infinity, ease: "easeInOut" }}
    >
      {children}
    </motion.div>
  );
}