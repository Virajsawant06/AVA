import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'AVA Voice Assistant',
  description: 'Local AI Voice Assistant Dashboard',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}