import Image from "next/image";
import Link from "next/link";
import { Geist, Geist_Mono, Fraunces } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

const fraunces = Fraunces({
  variable: "--font-fraunces",
  subsets: ["latin"],
  weight: ["500", "600", "700"],
});

export const metadata = {
  title: "Moodlize",
  description: "Daily check-in dashboard.",
};

export default function RootLayout({ children }) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} ${fraunces.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-[var(--background)] text-[var(--foreground)]">
        <header className="flex justify-center py-6 px-4">
          <Link
            href="/"
            aria-label="Moodlize — home"
            className="inline-block transition-transform duration-200 ease-out hover:scale-105 hover:-rotate-1 active:scale-95"
          >
            <Image
              src="/moodlize_img.png"
              alt="Moodlize"
              width={160}
              height={200}
              priority
              className="h-auto w-auto"
            />
          </Link>
        </header>
        {children}
      </body>
    </html>
  );
}
