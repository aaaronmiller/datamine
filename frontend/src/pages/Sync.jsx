import React, { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { RefreshCw, CheckCircle, XCircle, Database } from 'lucide-react'

const sources = [
  { id: 'claude_code', name: 'Claude Code', description: 'Claude Code session files' },
  { id: 'openai', name: 'OpenAI', description: 'OpenAI conversation exports' },
  { id: 'anthropic', name: 'Anthropic', description: 'Anthropic conversation exports' },
  { id: 'gemini', name: 'Google Gemini', description: 'Google Gemini conversation exports' },
]

const Sync = () => {
  const queryClient = useQueryClient()
  const [selectedSource, setSelectedSource] = useState('claude_code')
  const [sourcePath, setSourcePath] = useState('')
  const [syncResult, setSyncResult] = useState(null)

  const syncMutation = useMutation({
    mutationFn: ({ source, path }) => api.syncSource(source, path).then(res => res.data),
    onSuccess: (data) => {
      setSyncResult({ success: true, data })
      queryClient.invalidateQueries({ queryKey: ['stats'] })
      queryClient.invalidateQueries({ queryKey: ['conversations'] })
    },
    onError: (error) => {
      setSyncResult({ success: false, error: error.message })
    }
  })

  const handleSync = (e) => {
    e.preventDefault()
    if (sourcePath.trim()) {
      setSyncResult(null)
      syncMutation.mutate({ source: selectedSource, path: sourcePath })
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-gray-900">Sync Data Sources</h2>
        <p className="mt-2 text-gray-600">
          Import conversations from various AI platforms
        </p>
      </div>

      {/* Sync Form */}
      <div className="card">
        <form onSubmit={handleSync} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">
              Select Data Source
            </label>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {sources.map(source => (
                <button
                  key={source.id}
                  type="button"
                  onClick={() => setSelectedSource(source.id)}
                  className={`
                    p-4 rounded-lg border-2 text-left transition-all
                    ${selectedSource === source.id
                      ? 'border-blue-600 bg-blue-50'
                      : 'border-gray-200 hover:border-gray-300'
                    }
                  `}
                >
                  <div className="flex items-start space-x-3">
                    <Database className={`w-5 h-5 mt-1 ${
                      selectedSource === source.id ? 'text-blue-600' : 'text-gray-400'
                    }`} />
                    <div>
                      <h4 className="font-semibold text-gray-900">{source.name}</h4>
                      <p className="text-sm text-gray-600 mt-1">{source.description}</p>
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Source Path
            </label>
            <input
              type="text"
              className="input"
              placeholder="/path/to/data/folder"
              value={sourcePath}
              onChange={(e) => setSourcePath(e.target.value)}
              required
            />
            <p className="mt-2 text-sm text-gray-500">
              Enter the full path to the directory containing your exported data
            </p>
          </div>

          <button
            type="submit"
            className="btn btn-primary flex items-center space-x-2"
            disabled={syncMutation.isPending || !sourcePath.trim()}
          >
            <RefreshCw className={`w-4 h-4 ${syncMutation.isPending ? 'animate-spin' : ''}`} />
            <span>{syncMutation.isPending ? 'Syncing...' : 'Start Sync'}</span>
          </button>
        </form>
      </div>

      {/* Sync Result */}
      {syncResult && (
        <div className={`card ${syncResult.success ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
          <div className="flex items-start space-x-3">
            {syncResult.success ? (
              <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0" />
            ) : (
              <XCircle className="w-6 h-6 text-red-600 flex-shrink-0" />
            )}

            <div className="flex-1">
              <h3 className={`font-semibold ${syncResult.success ? 'text-green-900' : 'text-red-900'}`}>
                {syncResult.success ? 'Sync Completed Successfully' : 'Sync Failed'}
              </h3>

              {syncResult.success ? (
                <div className="mt-2 space-y-1 text-sm text-green-800">
                  <p>Items processed: {syncResult.data.items_processed}</p>
                  <p>Items added: {syncResult.data.items_added}</p>
                  <p>Items updated: {syncResult.data.items_updated}</p>
                </div>
              ) : (
                <p className="mt-2 text-sm text-red-800">
                  {syncResult.error}
                </p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Instructions */}
      <div className="card bg-blue-50 border border-blue-200">
        <h3 className="font-semibold text-blue-900 mb-3">How to Export Data</h3>
        <div className="space-y-4 text-sm text-blue-800">
          <div>
            <h4 className="font-medium">Claude Code</h4>
            <p>Usually located in your home directory at ~/.claude_code or similar</p>
          </div>
          <div>
            <h4 className="font-medium">OpenAI</h4>
            <p>Go to Settings → Data Controls → Export data on chat.openai.com</p>
          </div>
          <div>
            <h4 className="font-medium">Anthropic</h4>
            <p>Request data export from your Anthropic account settings</p>
          </div>
          <div>
            <h4 className="font-medium">Google Gemini</h4>
            <p>Use Google Takeout to export your Gemini conversation data</p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Sync
