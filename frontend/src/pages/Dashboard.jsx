import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../api/client'
import { MessageSquare, MessagesSquare, Database as DatabaseIcon, Tag } from 'lucide-react'

const StatCard = ({ title, value, icon: Icon, subtitle }) => (
  <div className="card">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-medium text-gray-600">{title}</p>
        <p className="text-3xl font-bold text-gray-900 mt-2">{value?.toLocaleString() || 0}</p>
        {subtitle && <p className="text-sm text-gray-500 mt-1">{subtitle}</p>}
      </div>
      <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
        <Icon className="w-6 h-6 text-blue-600" />
      </div>
    </div>
  </div>
)

const Dashboard = () => {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['stats'],
    queryFn: () => api.getStats().then(res => res.data)
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading statistics...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-gray-900">Dashboard</h2>
        <p className="mt-2 text-gray-600">Overview of your AI conversation data</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Conversations"
          value={stats?.total_conversations}
          icon={MessagesSquare}
        />
        <StatCard
          title="Total Messages"
          value={stats?.total_messages}
          icon={MessageSquare}
        />
        <StatCard
          title="User Prompts"
          value={stats?.total_user_prompts}
          icon={DatabaseIcon}
          subtitle="Your inputs to AI models"
        />
        <StatCard
          title="Indexed Messages"
          value={stats?.vector_store?.total_messages}
          icon={Tag}
          subtitle="Available for semantic search"
        />
      </div>

      {/* Sources */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Sources</h3>
        <div className="space-y-3">
          {Object.entries(stats?.sources || {}).map(([source, count]) => (
            <div key={source} className="flex items-center justify-between">
              <span className="text-gray-700 capitalize">{source.replace('_', ' ')}</span>
              <span className="text-2xl font-semibold text-gray-900">{count}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Top Projects */}
      {stats?.top_projects?.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Projects</h3>
          <div className="space-y-3">
            {stats.top_projects.map((project, idx) => (
              <div key={idx} className="flex items-center justify-between">
                <span className="text-gray-700">{project.name}</span>
                <span className="text-gray-600">{project.count} conversations</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default Dashboard
