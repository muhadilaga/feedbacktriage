import "./globals.css";
export const metadata = { title: "FeedbackTriage", description: "Triage user feedback with Fireworks models" };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="id"><body className="bg-slate-50 text-slate-900">{children}</body></html>;
}
