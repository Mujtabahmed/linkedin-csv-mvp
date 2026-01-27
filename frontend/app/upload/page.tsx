'use client'

import { useState } from 'react'
import api from '@/lib/api'
import { UploadResponse } from '@/lib/types'

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null)
  const [uploadedBy, setUploadedBy] = useState('')
  const [uploadedByEmail, setUploadedByEmail] = useState('')
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<UploadResponse | null>(null)
  const [dragActive, setDragActive] = useState(false)
  const [progress, setProgress] = useState(0)

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0]
      if (droppedFile.name.endsWith('.csv')) {
        setFile(droppedFile)
        setResult(null)
      } else {
        alert('Please upload a CSV file')
      }
    }
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setResult(null)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!file || !uploadedBy || !uploadedByEmail) {
      alert('Please fill in all fields')
      return
    }

    setUploading(true)
    setProgress(0)

    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress(prev => {
        if (prev >= 90) {
          clearInterval(progressInterval)
          return 90
        }
        return prev + 10
      })
    }, 200)

    try {
      const response = await api.uploadCSV(file, uploadedBy, uploadedByEmail)
      clearInterval(progressInterval)
      setProgress(100)
      setResult(response)

      if (response.status === 'completed') {
        // Auto-run enrichment and scoring
        setTimeout(async () => {
          try {
            await api.enrichPersons(undefined, 100)
            await api.calculateScores(undefined, 100)
          } catch (err) {
            console.error('Background processing error:', err)
          }
        }, 1000)
      }
    } catch (error) {
      clearInterval(progressInterval)
      console.error('Upload failed:', error)
      setResult({
        upload_id: '',
        status: 'failed',
        error: 'Upload failed. Please try again.',
      })
    } finally {
      setUploading(false)
      setTimeout(() => setProgress(0), 2000)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Header */}
      <div className="text-center mb-8">
        <div className="text-5xl mb-4">📤</div>
        <h1 className="text-4xl font-bold text-gray-900 mb-3">Upload LinkedIn Connections</h1>
        <p className="text-lg text-gray-600">Transform your network into qualified prospects</p>
      </div>

      {/* Main Upload Card */}
      <div className="bg-white rounded-2xl shadow-xl p-8 mb-8">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Name Input */}
          <div>
            <label className="block text-sm font-bold text-gray-700 mb-2">
              👤 Your Name
            </label>
            <input
              type="text"
              value={uploadedBy}
              onChange={(e) => setUploadedBy(e.target.value)}
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
              placeholder="John Doe"
              required
            />
          </div>

          {/* Email Input */}
          <div>
            <label className="block text-sm font-bold text-gray-700 mb-2">
              ✉️ Your Email
            </label>
            <input
              type="email"
              value={uploadedByEmail}
              onChange={(e) => setUploadedByEmail(e.target.value)}
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
              placeholder="john@emberai.com"
              required
            />
          </div>

          {/* Drag & Drop Area */}
          <div>
            <label className="block text-sm font-bold text-gray-700 mb-2">
              📁 LinkedIn CSV File
            </label>
            <div
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              className={`relative border-4 border-dashed rounded-2xl p-12 text-center transition-all ${
                dragActive
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-300 hover:border-blue-400 bg-gray-50'
              }`}
            >
              <input
                type="file"
                accept=".csv"
                onChange={handleFileChange}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
              />

              {file ? (
                <div className="space-y-3">
                  <div className="text-5xl">✅</div>
                  <div className="font-bold text-gray-900">{file.name}</div>
                  <div className="text-sm text-gray-600">
                    {(file.size / 1024).toFixed(2)} KB
                  </div>
                  <button
                    type="button"
                    onClick={() => setFile(null)}
                    className="text-sm text-red-600 hover:text-red-700 font-medium"
                  >
                    Remove file
                  </button>
                </div>
              ) : (
                <div className="space-y-3">
                  <div className="text-5xl">📂</div>
                  <div className="font-bold text-gray-900">
                    Drag & drop your CSV here
                  </div>
                  <div className="text-sm text-gray-600">or click to browse</div>
                  <div className="text-xs text-gray-500">Maximum file size: 10 MB</div>
                </div>
              )}
            </div>
          </div>

          {/* Progress Bar */}
          {uploading && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm font-medium text-gray-700">
                <span>Uploading...</span>
                <span>{progress}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                <div
                  className="bg-gradient-to-r from-blue-500 to-blue-600 h-full rounded-full transition-all duration-300"
                  style={{ width: `${progress}%` }}
                ></div>
              </div>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={uploading || !file}
            className="w-full bg-gradient-to-r from-blue-600 to-blue-700 text-white py-4 px-6 rounded-xl hover:from-blue-700 hover:to-blue-800 disabled:from-gray-400 disabled:to-gray-500 disabled:cursor-not-allowed font-bold text-lg shadow-lg hover:shadow-xl transform hover:-translate-y-1 transition-all duration-200"
          >
            {uploading ? (
              <span className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Processing...
              </span>
            ) : (
              '🚀 Upload & Process'
            )}
          </button>
        </form>

        {/* Result Messages */}
        {result && (
          <div
            className={`mt-6 p-6 rounded-xl border-2 ${
              result.status === 'completed'
                ? 'bg-green-50 border-green-300'
                : 'bg-red-50 border-red-300'
            }`}
          >
            <div className="flex items-start">
              <div className="text-3xl mr-4">
                {result.status === 'completed' ? '✅' : '❌'}
              </div>
              <div className="flex-1">
                <h3 className="font-bold text-lg mb-2">
                  {result.status === 'completed' ? 'Upload Successful!' : 'Upload Failed'}
                </h3>
                {result.status === 'completed' && (
                  <div className="space-y-2 text-sm text-gray-700">
                    <div className="flex justify-between">
                      <span className="font-medium">Persons created:</span>
                      <span className="font-bold text-green-600">{result.persons_created}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="font-medium">Companies created:</span>
                      <span className="font-bold text-green-600">{result.companies_created}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="font-medium">Total rows:</span>
                      <span className="font-bold text-green-600">{result.row_count}</span>
                    </div>
                    <div className="mt-4 p-3 bg-blue-100 rounded-lg">
                      <p className="text-blue-800 font-medium flex items-center">
                        <svg className="animate-spin h-4 w-4 mr-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                        AI enrichment and ICP scoring in progress...
                      </p>
                    </div>
                  </div>
                )}
                {result.error && (
                  <p className="text-sm text-red-700 font-medium">{result.error}</p>
                )}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Instructions Card */}
      <div className="bg-gradient-to-r from-blue-500 to-blue-600 rounded-2xl shadow-xl p-8 text-white">
        <h3 className="font-bold text-2xl mb-4 flex items-center">
          <span className="mr-2">💡</span>
          How to Export from LinkedIn
        </h3>
        <ol className="space-y-3 text-white/90">
          <li className="flex items-start">
            <span className="flex-shrink-0 w-8 h-8 bg-white/20 rounded-full flex items-center justify-center font-bold mr-3">1</span>
            <span>Go to LinkedIn Settings & Privacy</span>
          </li>
          <li className="flex items-start">
            <span className="flex-shrink-0 w-8 h-8 bg-white/20 rounded-full flex items-center justify-center font-bold mr-3">2</span>
            <span>Click "Get a copy of your data"</span>
          </li>
          <li className="flex items-start">
            <span className="flex-shrink-0 w-8 h-8 bg-white/20 rounded-full flex items-center justify-center font-bold mr-3">3</span>
            <span>Select "Connections" only</span>
          </li>
          <li className="flex items-start">
            <span className="flex-shrink-0 w-8 h-8 bg-white/20 rounded-full flex items-center justify-center font-bold mr-3">4</span>
            <span>Click "Request archive"</span>
          </li>
          <li className="flex items-start">
            <span className="flex-shrink-0 w-8 h-8 bg-white/20 rounded-full flex items-center justify-center font-bold mr-3">5</span>
            <span>Download the CSV file when ready (usually within 10 minutes)</span>
          </li>
        </ol>
      </div>
    </div>
  )
}
