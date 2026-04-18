"use client";

import { useEffect } from "react";

const COLORS = [
  "#f4c842", // yellow
  "#8fcaa8", // green
  "#f0b39e", // peach
  "#a6c4db", // blue
  "#b5a7d4", // lavender
];

export default function Confetti({ trigger = false, duration = 3000 }) {
  useEffect(() => {
    if (!trigger) return;

    const pieces = [];
    const container = document.body;

    // Create 50 confetti pieces
    for (let i = 0; i < 50; i++) {
      const piece = document.createElement("div");
      piece.className = "confetti-piece";
      piece.style.left = `${Math.random() * 100}%`;
      piece.style.backgroundColor = COLORS[Math.floor(Math.random() * COLORS.length)];
      piece.style.animationDelay = `${Math.random() * 0.5}s`;
      piece.style.animationDuration = `${2 + Math.random() * 1}s`;
      
      // Random shapes
      if (Math.random() > 0.5) {
        piece.style.borderRadius = "50%";
      }
      
      container.appendChild(piece);
      pieces.push(piece);
    }

    // Cleanup after animation
    const cleanup = setTimeout(() => {
      pieces.forEach((piece) => {
        if (piece.parentNode) {
          piece.parentNode.removeChild(piece);
        }
      });
    }, duration);

    return () => {
      clearTimeout(cleanup);
      pieces.forEach((piece) => {
        if (piece.parentNode) {
          piece.parentNode.removeChild(piece);
        }
      });
    };
  }, [trigger, duration]);

  return null;
}

// Made with Bob
