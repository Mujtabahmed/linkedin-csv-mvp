'use client'

import { useEffect, useState } from 'react'
import api from '@/lib/api'
import { Prospect } from '@/lib/types'

export default function ProspectsPage() {
  const [prospects, setProspects] = useState<Prospect[]>([])
  const [loading, setLoading] = useState(true)
  const [tier, setTier] = useState<string>('')
  const [minScore, setMinScore] = useState(0)

  useEffect(() => {
    loadProspects()
  }, [])

  const loadProspects = async () => {
    setLoading(true)
    try {
      const response = await api.getLeaderboard(tier || undefined, minScore, 100)
      setProspects(response.prospects)
    } catch (error) {
      console.error('Failed to load prospects:', error)
    } finally {
      setLoading(false)
    }
  }

  const getTierBadge = (tier: string) => {
    const badges = {
      A: { bg: 'bg-gradient-to-r from-green-500 to-green-600', text: 'text-white', icon: '🏆' },
      B: { bg: 'bg-gradient-to-r from-blue-500 to-blue-600', text: 'text-white', icon: '⭐' },
      C: { bg: 'bg-gradient-to-r from-yellow-500 to-yellow-600', text: 'text-white', icon: '👍' },
      D: { bg: 'bg-gradient-to-r from-gray-500 to-gray-600', text: 'text-white', icon: '📋' },
    }
    const badge = badges[tier as keyof typeof badges] || badges.D
    return (
      <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-bold ${badge.bg} ${badge.text} shadow-sm`}>
        <span className="mr-1">{badge.icon}</span>
        Tier {tier}
      </span>
    )
  }

  const getScoreBadge = (score: number) => {
    if (score >= 80) return 'bg-green-100 text-green-800 border-green-300'
    if (score >= 60) return 'bg-blue-100 text-blue-800 border-blue-300'
    if (score >= 40) return 'bg-yellow-100 text-yellow-800 border-yellow-300'
    return 'bg-gray-100 text-gray-800 border-gray-300'
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Header */}
      <div className="text-center mb-8">
        <div className="text-5xl mb-4">⭐</div>
        <h1 className="text-4xl font-bold text-gray-900 mb-3">ICP Prospects Leaderboard</h1>
        <p className="text-lg text-gray-600">Your top-scored prospects, ranked by AI</p>
      </div>

      {/* Filters Card */}
      <div className="bg-white rounded-2xl shadow-xl p-6 mb-8">
        <h2 className="text-lg font-bold text-gray-900 mb-4 flex items-center">
          <span className="mr-2">🔧</span>
          Filters
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-bold text-gray-700 mb-2">
              🎯 ICP Tier
            </label>
            <select
              value={tier}
              onChange={(e) => setTier(e.target.value)}
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all font-medium"
            >
              <option value="">All Tiers</option>
              <option value="A">🏆 Tier A (80-100)</option>
              <option value="B">⭐ Tier B (60-79)</option>
              <option value="C">👍 Tier C (40-59)</option>
              <option value="D">📋 Tier D (0-39)</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-bold text-gray-700 mb-2">
              📊 Minimum Score
            </label>
            <input
              type="number"
              value={minScore}
              onChange={(e) => setMinScore(parseInt(e.target.value) || 0)}
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all font-medium"
              min="0"
              max="100"
            />
          </div>

          <div className="flex items-end">
            <button
              onClick={loadProspects}
              className="w-full px-6 py-3 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-xl font-bold hover:from-blue-700 hover:to-blue-800 shadow-lg hover:shadow-xl transform hover:-translate-y-1 transition-all duration-200"
            >
              🔍 Apply Filters
            </button>
          </div>
        </div>
      </div>

      {/* Results */}
      {loading ? (
        <div className="bg-white rounded-2xl shadow-xl p-12 text-center">
          <div className="inline-flex items-center justify-center space-x-2 mb-4">
            <div className="w-3 h-3 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
            <div className="w-3 h-3 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
            <div className="w-3 h-3 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
          </div>
          <p className="text-gray-600 font-medium">Loading prospects...</p>
        </div>
      ) : prospects.length > 0 ? (
        <div className="bg-white rounded-2xl shadow-xl overflow-hidden">
          <div className="p-6 bg-gradient-to-r from-blue-50 to-purple-50 border-b-2 border-gray-200">
            <h2 className="text-xl font-bold text-gray-900 flex items-center">
              <span className="mr-2">📈</span>
              {prospects.length} Prospects Found
            </h2>
          </div>

          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Rank
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Contact
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Title & Company
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Profile
                  </th>
                  <th className="px-6 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">
                    ICP Score
                  </th>
                  <th className="px-6 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Tier
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-100">
                {prospects.map((prospect, idx) => (
                  <tr
                    key={idx}
                    className="hover:bg-blue-50 transition-colors cursor-pointer"
                  >
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center justify-center w-8 h-8 bg-gradient-to-br from-blue-500 to-blue-600 text-white rounded-full font-bold text-sm">
                        {idx + 1}
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center">
                        <div className="flex-shrink-0 h-12 w-12 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex items-center justify-center text-white font-bold text-lg">
                          {prospect.person.full_name?.charAt(0) || '?'}
                        </div>
                        <div className="ml-4">
                          <div className="text-sm font-bold text-gray-900">
                            {prospect.person.full_name}
                          </div>
                          {prospect.person.email && (
                            <div className="text-xs text-gray-500">{prospect.person.email}</div>
                          )}
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <div className="text-sm font-medium text-gray-900">
                        {prospect.person.current_title || 'No title'}
                      </div>
                      <div className="text-sm text-gray-600 flex items-center mt-1">
                        <span className="mr-1">🏢</span>
                        {prospect.company?.name || prospect.person.current_company || 'No company'}
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex flex-col space-y-1">
                        {prospect.person.seniority_level && (
                          <span className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-purple-100 text-purple-800">
                            📊 {prospect.person.seniority_level}
                          </span>
                        )}
                        {prospect.person.function && (
                          <span className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-blue-100 text-blue-800">
                            💼 {prospect.person.function}
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 text-center">
                      {prospect.person.overall_icp_score !== undefined && (
                        <div className={`inline-flex items-center px-4 py-2 rounded-xl border-2 ${getScoreBadge(prospect.person.overall_icp_score)} font-bold text-lg`}>
                          {prospect.person.overall_icp_score.toFixed(1)}
                        </div>
                      )}
                    </td>
                    <td className="px-6 py-4 text-center">
                      {prospect.person.icp_tier && getTierBadge(prospect.person.icp_tier)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-2xl shadow-xl p-12 text-center">
          <div className="text-6xl mb-4">🔍</div>
          <h3 className="text-2xl font-bold text-gray-900 mb-2">No Prospects Found</h3>
          <p className="text-gray-600 mb-6">Try adjusting your filters or upload more connections</p>
          <button
            onClick={() => {
              setTier('')
              setMinScore(0)
              loadProspects()
            }}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg font-bold hover:bg-blue-700 transition-colors"
          >
            Reset Filters
          </button>
        </div>
      )}
    </div>
  )
}
