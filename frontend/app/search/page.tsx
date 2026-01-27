'use client'

import { useState } from 'react'
import api from '@/lib/api'
import { Prospect } from '@/lib/types'

export default function SearchPage() {
  const [results, setResults] = useState<Prospect[]>([])
  const [loading, setLoading] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [company, setCompany] = useState('')

  const handleSearch = async () => {
    setLoading(true)
    try {
      const response = await api.searchProspects({
        query: searchQuery || undefined,
        company: company || undefined,
        limit: 50,
      })
      setResults(response.results)
    } catch (error) {
      console.error('Search failed:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Search Connections</h1>

      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Search Query
            </label>
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by name, title..."
              className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Company
            </label>
            <input
              type="text"
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              placeholder="Filter by company name"
              className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
            />
          </div>
        </div>

        <button
          onClick={handleSearch}
          className="w-full md:w-auto px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
        >
          Search
        </button>
      </div>

      {loading ? (
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Searching...</p>
        </div>
      ) : results.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {results.map((prospect, idx) => (
            <div key={idx} className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
              <h3 className="font-bold text-lg text-gray-900 mb-2">
                {prospect.person.full_name}
              </h3>
              <p className="text-sm text-gray-600 mb-1">
                {prospect.person.current_title || 'No title'}
              </p>
              <p className="text-sm text-gray-600 mb-3">
                {prospect.company?.name || prospect.person.current_company || 'No company'}
              </p>

              {prospect.person.overall_icp_score && (
                <div className="flex items-center justify-between pt-3 border-t border-gray-200">
                  <span className="text-sm text-gray-500">ICP Score</span>
                  <span className="font-bold text-blue-600">
                    {prospect.person.overall_icp_score.toFixed(1)}
                  </span>
                </div>
              )}

              {prospect.person.icp_tier && (
                <div className="mt-2">
                  <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                    prospect.person.icp_tier === 'A' ? 'bg-green-100 text-green-800' :
                    prospect.person.icp_tier === 'B' ? 'bg-blue-100 text-blue-800' :
                    prospect.person.icp_tier === 'C' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-red-100 text-red-800'
                  }`}>
                    Tier {prospect.person.icp_tier}
                  </span>
                </div>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12 bg-white rounded-lg shadow-md">
          <p className="text-gray-600">No results found. Try a different search.</p>
        </div>
      )}
    </div>
  )
}
