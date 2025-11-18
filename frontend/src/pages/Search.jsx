import React, { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { Search as SearchIcon, Sparkles } from 'lucide-react'

const SearchResultCard = ({ result }) => (
  <Link
    to={`/conversations/${result.conversation_id}`}
    className="card hover:shadow-lg transition-shadow duration-200"
  >
    <div className="flex items-start justify-between mb-3">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 mb-1">
          {result.conversation_title}
        </h3>
        <div className="flex items-center space-x-2">
          <span className="px-2 py-1 text-xs font-medium rounded bg-blue-100 text-blue-800 capitalize">
            {result.message.role}
          </span>
          <span className="text-sm text-gray-600">
            Relevance: {(result.relevance * 100).toFixed(1)}%
          </span>
        </div>
      </div>
    </div>

    <div className="bg-gray-50 p-4 rounded border border-gray-200">
      <pre className="whitespace-pre-wrap font-sans text-sm text-gray-800 line-clamp-6">
        {result.message.content_preview}
      </pre>
    </div>
  </Link>
)

const Search = () => {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])

  const searchMutation = useMutation({
    mutationFn: (searchQuery) => api.semanticSearch(searchQuery, 20).then(res => res.data),
    onSuccess: (data) => setResults(data)
  })

  const handleSearch = (e) => {
    e.preventDefault()
    if (query.trim()) {
      searchMutation.mutate(query)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-gray-900">Semantic Search</h2>
        <p className="mt-2 text-gray-600">
          Search your conversations using AI-powered semantic search
        </p>
      </div>

      {/* Search Form */}
      <div className="card">
        <form onSubmit={handleSearch} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Search Query
            </label>
            <div className="relative">
              <input
                type="text"
                className="input pr-12"
                placeholder="e.g., How to implement authentication in React..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
              <div className="absolute right-3 top-1/2 -translate-y-1/2">
                <Sparkles className="w-5 h-5 text-blue-600" />
              </div>
            </div>
            <p className="mt-2 text-sm text-gray-500">
              Enter a natural language query to find similar conversations and messages
            </p>
          </div>

          <button
            type="submit"
            className="btn btn-primary flex items-center space-x-2"
            disabled={searchMutation.isPending || !query.trim()}
          >
            <SearchIcon className="w-4 h-4" />
            <span>{searchMutation.isPending ? 'Searching...' : 'Search'}</span>
          </button>
        </form>
      </div>

      {/* Results */}
      {searchMutation.isError && (
        <div className="card bg-red-50 border border-red-200">
          <p className="text-red-800">
            Error performing search. Please try again.
          </p>
        </div>
      )}

      {results.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">
              Search Results ({results.length})
            </h3>
          </div>

          <div className="grid grid-cols-1 gap-4">
            {results.map((result, idx) => (
              <SearchResultCard key={idx} result={result} />
            ))}
          </div>
        </div>
      )}

      {searchMutation.isSuccess && results.length === 0 && (
        <div className="card text-center py-12">
          <p className="text-gray-500">No results found for your query</p>
        </div>
      )}
    </div>
  )
}

export default Search
