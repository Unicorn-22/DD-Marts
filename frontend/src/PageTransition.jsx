import { AnimatePresence, motion } from "motion/react";
import { useLocation, useNavigationType, useOutlet } from "react-router-dom";
import { EASE } from "./tokens";

/* Use in your layout route in place of <Outlet />. Header and footer stay still. */
export default function AnimatedOutlet() {
  const { pathname } = useLocation();
  const navType = useNavigationType();
  const outlet = useOutlet();

  return (
    <AnimatePresence
      mode="wait"
      onExitComplete={() => navType !== "POP" && window.scrollTo(0, 0)}
    >
      <motion.div
        key={pathname}
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0, transition: { duration: 0.5, ease: EASE } }}
        exit={{ opacity: 0, y: -8, transition: { duration: 0.22 } }}
      >
        {outlet}
      </motion.div>
    </AnimatePresence>
  );
}