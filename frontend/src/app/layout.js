import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata = {
  title: "Moodlyse",
  description: "Moodlyse — dashboard codziennej analizy samopoczucia i trendów psychofizycznych.",
};

export default function RootLayout({ children }) {
  return (
    <html
      lang="pl"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-[radial-gradient(circle_at_top,_rgba(134,239,172,0.45),_transparent_34%),radial-gradient(circle_at_bottom_right,_rgba(187,247,208,0.55),_transparent_28%),linear-gradient(180deg,_#f7fdf8_0%,_#eff9f1_45%,_#e8f5ea_100%)] text-slate-900">
        {children}
      </body>
    </html>
  );
}
