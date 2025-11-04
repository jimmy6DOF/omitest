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
    id: .id,
    type: .type,
    timestamp: .timestamp,
    timestampEdited: .timestampEdited,
    content: .content,
    author: {
      id: .author.id,
      name: .author.name,
      nickname: .author.nickname
    },
    attachments: .attachments,
    embeds: .embeds,
    mentions: [.mentions[] | {
      id: .id,
      name: .name,
      nickname: .nickname
    }],
    reference: {
      messageId: .reference.messageId,
      channelId: .reference.channelId,
      guildId: .reference.guildId
    }
  }],
  messageCount: .messageCount
}