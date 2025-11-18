import React, { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api } from '../api/client'
import { format } from 'date-fns'
import { ArrowLeft, User, Bot, Copy, Maximize2 } from 'lucide-react'

const Message = ({ message, onExpand }) => {
  const [copied, setCopied] = useState(false)

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content_preview)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className={`flex space-x-4 ${message.role === 'user' ? 'bg-blue-50' : 'bg-white'} p-6 rounded-lg`}>
      <div className="flex-shrink-0">
        <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
          message.role === 'user' ? 'bg-blue-600' : 'bg-gray-600'
        }`}>
          {message.role === 'user' ? (
            <User className="w-6 h-6 text-white" />
          ) : (
            <Bot className="w-6 h-6 text-white" />
          )}
        </div>
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-900 capitalize">
            {message.role}
          </span>
          <div className="flex items-center space-x-2">
            <span className="text-xs text-gray-500">
              {format(new Date(message.timestamp), 'MMM d, yyyy h:mm a')}
            </span>
            <button
              onClick={handleCopy}
              className="p-1 hover:bg-gray-200 rounded transition-colors"
              title="Copy message"
            >
              <Copy className="w-4 h-4 text-gray-600" />
            </button>
            <button
              onClick={() => onExpand(message.id)}
              className="p-1 hover:bg-gray-200 rounded transition-colors"
              title="View full message"
            >
              <Maximize2 className="w-4 h-4 text-gray-600" />
            </button>
          </div>
        </div>

        <div className="prose prose-sm max-w-none">
          <pre className="whitespace-pre-wrap font-sans text-gray-800">
            {message.content_preview}
          </pre>
        </div>

        {message.token_count && (
          <div className="mt-2 text-xs text-gray-500">
            ~{message.token_count.toLocaleString()} tokens
          </div>
        )}
      </div>
    </div>
  )
}

const ConversationDetail = () => {
  const { id } = useParams()
  const [expandedMessage, setExpandedMessage] = useState(null)

  const { data: conversation, isLoading } = useQuery({
    queryKey: ['conversation', id],
    queryFn: () => api.getConversation(id).then(res => res.data)
  })

  const { data: fullMessage } = useQuery({
    queryKey: ['fullMessage', expandedMessage],
    queryFn: () => api.getFullMessage(expandedMessage).then(res => res.data),
    enabled: !!expandedMessage
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading conversation...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <Link to="/conversations" className="inline-flex items-center space-x-2 text-blue-600 hover:text-blue-800 mb-4">
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Conversations</span>
        </Link>

        <div className="card">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">{conversation.title}</h2>

              <div className="flex items-center space-x-3 text-sm">
                <span className="px-3 py-1 rounded bg-blue-100 text-blue-800 font-medium">
                  {conversation.source.replace('_', ' ')}
                </span>
                {conversation.project && (
                  <span className="px-3 py-1 rounded bg-green-100 text-green-800 font-medium">
                    {conversation.project}
                  </span>
                )}
                <span className="text-gray-600">
                  {conversation.messages.length} messages
                </span>
                <span className="text-gray-600">
                  {format(new Date(conversation.created_at), 'MMM d, yyyy')}
                </span>
              </div>

              {conversation.tags.length > 0 && (
                <div className="flex flex-wrap gap-2 mt-3">
                  {conversation.tags.map(tag => (
                    <span key={tag.id} className="px-2 py-1 text-xs rounded bg-gray-100 text-gray-700">
                      {tag.name}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="space-y-4">
        {conversation.messages.map(message => (
          <Message
            key={message.id}
            message={message}
            onExpand={setExpandedMessage}
          />
        ))}
      </div>

      {/* Full Message Modal */}
      {expandedMessage && fullMessage && (
        <div
          className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
          onClick={() => setExpandedMessage(null)}
        >
          <div
            className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-auto p-6"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold">Full Message</h3>
              <button
                onClick={() => setExpandedMessage(null)}
                className="text-gray-500 hover:text-gray-700"
              >
                Close
              </button>
            </div>
            <pre className="whitespace-pre-wrap font-mono text-sm bg-gray-50 p-4 rounded">
              {fullMessage.content}
            </pre>
          </div>
        </div>
      )}
    </div>
  )
}

export default ConversationDetail
