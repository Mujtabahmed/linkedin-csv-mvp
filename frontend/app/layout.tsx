import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import Link from 'next/link'
import { usePathname } from 'next/navigation'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'LinkedIn ICP Matching System',
  description: 'AI-powered prospect discovery using LinkedIn connection data',
}

function NavLink({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <Link
      href={href}
      className="flex items-center px-4 py-2 rounded-lg hover:bg-blue-700 transition-all duration-200 font-medium"
    >
      {children}
    </Link>
  )
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <nav className="bg-gradient-to-r from-blue-600 to-blue-800 text-white shadow-xl">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center h-16">
              <div className="flex items-center space-x-2">
                <div className="text-2xl">🎯</div>
                <span className="text-xl font-bold">ICP Matcher</span>
              </div>

              <div className="flex space-x-1">
                <NavLink href="/">
                  <span className="mr-1">🏠</span> Dashboard
                </NavLink>
                <NavLink href="/upload">
                  <span className="mr-1">📤</span> Upload
                </NavLink>
                <NavLink href="/prospects">
                  <span className="mr-1">⭐</span> Prospects
                </NavLink>
                <NavLink href="/search">
                  <span className="mr-1">🔍</span> Search
                </NavLink>
              </div>
            </div>
          </div>
        </nav>

        <main className="min-h-screen bg-gradient-to-br from-gray-50 via-blue-50 to-gray-100">
          {children}
        </main>

        <footer className="bg-gray-900 text-gray-400 py-8 mt-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
            <p>LinkedIn ICP Matching System • Powered by AI</p>
            <p className="text-sm mt-2">Built with Next.js, FastAPI, Neo4j & OpenAI</p>
          </div>
        </footer>
      </body>
    </html>
  )
}
