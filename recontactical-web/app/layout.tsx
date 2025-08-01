import type { Metadata } from "next";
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

export const metadata: Metadata = {
  title: "reCONTACTICAL by ae.ltd",
  description: "Advanced OSINT contact discovery platform - Find and aggregate contact information with confidence",
  keywords: ["OSINT", "contact discovery", "social intelligence", "ae.ltd"],
  authors: [{ name: "ae.ltd" }],
  creator: "ae.ltd",
  publisher: "ae.ltd",
  openGraph: {
    type: "website",
    locale: "en_US",
    title: "reCONTACTICAL by ae.ltd",
    description: "Advanced OSINT contact discovery platform",
    siteName: "reCONTACTICAL",
  },
  twitter: {
    card: "summary_large_image",
    title: "reCONTACTICAL by ae.ltd",
    description: "Advanced OSINT contact discovery platform",
    creator: "@aeltd",
  },
  robots: {
    index: true,
    follow: true,
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased`}
        suppressHydrationWarning
      >
        {children}
      </body>
    </html>
  );
}
