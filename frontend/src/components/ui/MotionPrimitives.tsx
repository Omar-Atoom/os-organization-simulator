"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";

export function ShinyText({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return <span className={`shiny-text animate-shiny ${className}`}>{children}</span>;
}

export function BlurText({
  children,
  className = "",
  delay = 0,
}: {
  children: React.ReactNode;
  className?: string;
  delay?: number;
}) {
  return (
    <motion.span
      initial={{ opacity: 0, filter: "blur(6px)", y: 6 }}
      animate={{ opacity: 1, filter: "blur(0px)", y: 0 }}
      transition={{ duration: 0.45, delay, ease: [0.22, 1, 0.36, 1] }}
      className={`inline-block ${className}`}
    >
      {children}
    </motion.span>
  );
}

export function FadeContent({
  children,
  className = "",
  delay = 0,
}: {
  children: React.ReactNode;
  className?: string;
  delay?: number;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.38, delay, ease: [0.22, 1, 0.36, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

export function ClickSpark({
  children,
  color = "#38bdf8",
  className = "",
}: {
  children: React.ReactNode;
  color?: string;
  className?: string;
}) {
  const [pulse, setPulse] = useState(0);
  return (
    <div
      className={`relative inline-block ${className}`}
      onClick={() => setPulse((p) => p + 1)}
    >
      {children}
      {pulse > 0 && (
        <span
          key={pulse}
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 rounded-xl animate-ping opacity-30"
          style={{ border: `2px solid ${color}`, animationIterationCount: 1, animationDuration: "450ms" }}
        />
      )}
    </div>
  );
}
