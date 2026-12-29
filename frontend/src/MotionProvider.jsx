import { MotionConfig } from "motion/react";
import { CartFxProvider } from "./CartFx";
import "./motion.css";

export default function MotionProvider({ children }) {
  return (
    <MotionConfig reducedMotion="user">
      <CartFxProvider>{children}</CartFxProvider>
    </MotionConfig>
  );
}