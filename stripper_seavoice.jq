{
  guild: {
    id: .guild.id,
    name: .guild.name,
    iconUrl: .guild.iconUrl
  },
  channel: {
    id: .channel.id,
    type: .channel.type,
    categoryId: .channel.categoryId,
    category: .channel.category,
    name: .channel.name,
    topic: .channel.topic
  },
  dateRange: .dateRange,
  exportedAt: .exportedAt,
  messages: [.messages[] | {
    timestamp: .timestamp,
    content: .content,
  }],
  messageCount: .messageCount
}