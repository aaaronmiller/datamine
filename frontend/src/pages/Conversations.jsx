import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { formatDistanceToNow } from 'date-fns'
import { MessageSquare, Calendar, Tag as TagIcon } from 'lucide-react'

const ConversationCard = ({ conversation }) => (
  <Link
    to={`/conversations/${conversation.id}`}
    className="card hover:shadow-lg transition-shadow duration-200 cursor-pointer"
  >
    <div className="flex items-start justify-between">
      <div className="flex-1">
        <div className="flex items-center space-x-2 mb-2">
          <span className="px-2 py-1 text-xs font-medium rounded bg-blue-100 text-blue-800">
            {conversation.source.replace('_', ' ')}
          </span>
          {conversation.project && (
            <span className="px-2 py-1 text-xs font-medium rounded bg-green-100 text-green-800">
              {conversation.project}
            </span>
          )}
        </div>

        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          {conversation.title}
        </h3>

        <div className="flex items-center space-x-4 text-sm text-gray-600">
          <div className="flex items-center space-x-1">
            <MessageSquare className="w-4 h-4" />
            <span>{conversation.message_count} messages</span>
          </div>
          <div className="flex items-center space-x-1">
            <Calendar className="w-4 h-4" />
            <span>{formatDistanceToNow(new Date(conversation.updated_at))} ago</span>
          </div>
        </div>

        {conversation.tags.length > 0 && (
          <div className="flex items-center space-x-2 mt-3">
            <TagIcon className="w-4 h-4 text-gray-400" />
            <div className="flex flex-wrap gap-2">
              {conversation.tags.slice(0, 5).map(tag => (
                <span key={tag.id} className="px-2 py-1 text-xs rounded bg-gray-100 text-gray-700">
                  {tag.name}
                </span>
              ))}
              {conversation.tags.length > 5 && (
                <span className="px-2 py-1 text-xs text-gray-500">
                  +{conversation.tags.length - 5} more
                </span>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  </Link>
)

const Conversations = () => {
  const [filters, setFilters] = useState({
    query: '',
    source: null,
    project: null,
    limit: 20,
    offset: 0
  })

  const { data: conversations, isLoading } = useQuery({
    queryKey: ['conversations', filters],
    queryFn: () => api.searchConversations(filters).then(res => res.data)
  })

  const { data: projects } = useQuery({
    queryKey: ['projects'],
    queryFn: () => api.getProjects().then(res => res.data)
  })

  const { data: sources } = useQuery({
    queryKey: ['sources'],
    queryFn: () => api.getSources().then(res => res.data)
  })

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-gray-900">Conversations</h2>
        <p className="mt-2 text-gray-600">Browse all your AI conversations</p>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Search
            </label>
            <input
              type="text"
              className="input"
              placeholder="Search conversations..."
              value={filters.query}
              onChange={(e) => setFilters({ ...filters, query: e.target.value })}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Source
            </label>
            <select
              className="input"
              value={filters.source || ''}
              onChange={(e) => setFilters({ ...filters, source: e.target.value || null })}
            >
              <option value="">All Sources</option>
              {sources?.map(source => (
                <option key={source.name} value={source.name}>
                  {source.name.replace('_', ' ')} ({source.conversation_count})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Project
            </label>
            <select
              className="input"
              value={filters.project || ''}
              onChange={(e) => setFilters({ ...filters, project: e.target.value || null })}
            >
              <option value="">All Projects</option>
              {projects?.map(project => (
                <option key={project.name} value={project.name}>
                  {project.name} ({project.conversation_count})
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Conversations List */}
      {isLoading ? (
        <div className="flex items-center justify-center h-64">
          <div className="text-gray-500">Loading conversations...</div>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {conversations?.map(conversation => (
            <ConversationCard key={conversation.id} conversation={conversation} />
          ))}
          {conversations?.length === 0 && (
            <div className="card text-center py-12">
              <p className="text-gray-500">No conversations found</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default Conversations
