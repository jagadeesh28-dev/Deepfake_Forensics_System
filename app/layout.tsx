import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { SafetyShell } from "./_components/SafetyShell";
import { AuthProvider } from "../src/auth/AuthContext";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Deepfake Shield",
  description:
    "Victim-safe forensic reporting for suspected deepfakes. Frontend-only prototype; no login required.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased`}
      >
        <AuthProvider>
          <SafetyShell>{children}</SafetyShell>
        </AuthProvider>
      </body>
    </html>
  );
}
