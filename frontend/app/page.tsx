'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import api from '@/lib/api'
import { Stats } from '@/lib/types'

export default function Home() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadStats()
  }, [])

  const loadStats = async () => {
    try {
      const data = await api.getStats()
      setStats(data)
    } catch (error) {
      console.error('Failed to load stats:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Hero Section */}
      <div className="text-center mb-16">
        <div className="inline-block mb-4">
          <div className="text-6xl animate-bounce">🎯</div>
        </div>
        <h1 className="text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600 mb-6">
          LinkedIn ICP Matching System
        </h1>
        <p className="text-xl text-gray-700 max-w-3xl mx-auto leading-relaxed">
          Transform your LinkedIn connections into qualified prospects using <span className="font-bold text-blue-600">AI-powered enrichment</span> and intelligent scoring
        </p>
        <div className="flex justify-center gap-4 mt-8">
          <Link
            href="/upload"
            className="px-8 py-4 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-xl font-bold shadow-lg hover:shadow-xl transform hover:-translate-y-1 transition-all duration-200"
          >
            🚀 Get Started
          </Link>
          <Link
            href="/prospects"
            className="px-8 py-4 bg-white text-blue-600 rounded-xl font-bold shadow-lg hover:shadow-xl transform hover:-translate-y-1 transition-all duration-200 border-2 border-blue-600"
          >
            👀 View Prospects
          </Link>
        </div>
      </div>

      {/* Stats Section */}
      {loading ? (
        <div className="text-center py-12">
          <div className="inline-flex items-center justify-center space-x-2">
            <div className="w-4 h-4 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
            <div className="w-4 h-4 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
            <div className="w-4 h-4 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
          </div>
          <p className="mt-4 text-gray-600 font-medium">Loading your data...</p>
        </div>
      ) : stats ? (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
            <StatCard
              title="Total People"
              value={stats.total_people}
              icon="👥"
              gradient="from-blue-500 to-blue-600"
            />
            <StatCard
              title="Companies"
              value={stats.total_companies}
              icon="🏢"
              gradient="from-purple-500 to-purple-600"
            />
            <StatCard
              title="Avg ICP Score"
              value={stats.avg_icp_score?.toFixed(1) || '0'}
              icon="📊"
              gradient="from-green-500 to-green-600"
            />
            <StatCard
              title="Team Members"
              value={stats.total_team_members}
              icon="👨‍💼"
              gradient="from-orange-500 to-orange-600"
            />
          </div>

          {/* Tier Breakdown */}
          <div className="bg-white rounded-2xl shadow-xl p-8 mb-12">
            <h2 className="text-2xl font-bold text-gray-900 mb-6 flex items-center">
              <span className="mr-2">🎯</span>
              ICP Tier Distribution
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <TierCard tier="A" count={stats.tier_a_count} total={stats.total_people} color="green" label="Perfect Fit" />
              <TierCard tier="B" count={stats.tier_b_count} total={stats.total_people} color="blue" label="Good Fit" />
              <TierCard tier="C" count={stats.tier_c_count} total={stats.total_people} color="yellow" label="Possible Fit" />
              <TierCard tier="D" count={stats.tier_d_count} total={stats.total_people} color="red" label="Low Priority" />
            </div>
          </div>
        </>
      ) : (
        <div className="text-center py-12 bg-white rounded-2xl shadow-xl p-12">
          <div className="text-6xl mb-4">📂</div>
          <h3 className="text-2xl font-bold text-gray-900 mb-2">No Data Yet</h3>
          <p className="text-gray-600 mb-6">Upload your first LinkedIn CSV to get started!</p>
          <Link
            href="/upload"
            className="inline-block px-8 py-3 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-lg font-bold shadow-lg hover:shadow-xl transform hover:-translate-y-1 transition-all"
          >
            Upload Now
          </Link>
        </div>
      )}

      {/* Features Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mt-12">
        <FeatureCard
          icon="🤖"
          title="AI-Powered Enrichment"
          description="GPT-4o-mini analyzes job titles to extract seniority, function, and decision-making authority"
          color="blue"
        />
        <FeatureCard
          icon="🎯"
          title="Smart ICP Scoring"
          description="Weighted algorithm scores prospects on company fit, person fit, and relationship strength"
          color="purple"
        />
        <FeatureCard
          icon="🔗"
          title="Graph Insights"
          description="Neo4j-powered queries reveal introduction paths and hidden connections"
          color="green"
        />
      </div>
    </div>
  )
}

function StatCard({ title, value, icon, gradient }: { title: string; value: number | string; icon: string; gradient: string }) {
  return (
    <div className="relative overflow-hidden bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2">
      <div className={`absolute top-0 right-0 w-32 h-32 bg-gradient-to-br ${gradient} opacity-10 rounded-full -mr-16 -mt-16`}></div>
      <div className="p-6 relative">
        <div className="text-4xl mb-2">{icon}</div>
        <h3 className="text-sm font-semibold text-gray-600 uppercase tracking-wide mb-1">{title}</h3>
        <p className="text-4xl font-bold text-gray-900">{value}</p>
      </div>
    </div>
  )
}

function TierCard({ tier, count, total, color, label }: { tier: string; count: number; total: number; color: string; label: string }) {
  const percentage = total > 0 ? ((count / total) * 100).toFixed(1) : '0';

  const colors = {
    green: { bg: 'bg-green-100', text: 'text-green-800', border: 'border-green-300', gradient: 'from-green-500 to-green-600' },
    blue: { bg: 'bg-blue-100', text: 'text-blue-800', border: 'border-blue-300', gradient: 'from-blue-500 to-blue-600' },
    yellow: { bg: 'bg-yellow-100', text: 'text-yellow-800', border: 'border-yellow-300', gradient: 'from-yellow-500 to-yellow-600' },
    red: { bg: 'bg-red-100', text: 'text-red-800', border: 'border-red-300', gradient: 'from-red-500 to-red-600' },
  };

  const colorScheme = colors[color as keyof typeof colors];

  return (
    <div className={`${colorScheme.bg} border-2 ${colorScheme.border} rounded-xl p-6 hover:shadow-lg transition-all`}>
      <div className={`inline-block px-3 py-1 bg-gradient-to-r ${colorScheme.gradient} text-white text-sm font-bold rounded-full mb-3`}>
        Tier {tier}
      </div>
      <div className="text-3xl font-bold text-gray-900 mb-1">{count}</div>
      <div className="text-sm text-gray-600 mb-2">{label}</div>
      <div className="text-xs font-semibold text-gray-500">{percentage}% of total</div>
    </div>
  )
}

function FeatureCard({ icon, title, description, color }: { icon: string; title: string; description: string; color: string }) {
  const gradients = {
    blue: 'from-blue-500 to-blue-600',
    purple: 'from-purple-500 to-purple-600',
    green: 'from-green-500 to-green-600',
  };

  return (
    <div className="bg-white rounded-2xl shadow-lg p-8 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 border-t-4 border-transparent hover:border-blue-500">
      <div className={`inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br ${gradients[color as keyof typeof gradients]} rounded-2xl mb-4 text-3xl`}>
        {icon}
      </div>
      <h3 className="text-xl font-bold text-gray-900 mb-3">{title}</h3>
      <p className="text-gray-600 leading-relaxed">{description}</p>
    </div>
  )
}
