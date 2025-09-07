import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../services/api'

export const useChatStore = defineStore('chat', () => {
  const conversations = ref([])
  const currentConversation = ref(null)
  const messages = ref([])
  const loading = ref(false)

  const currentMessages = computed(() => {
    if (!currentConversation.value) return []
    return messages.value.filter(msg => 
      msg.conversation_id === currentConversation.value.id
    )
  })

  const fetchConversations = async () => {
    loading.value = true
    try {
      const response = await api.get('/conversations/')
      conversations.value = response.data.conversations
    } catch (error) {
      console.error('获取会话列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  const createConversation = async (title = '新对话') => {
    try {
      const response = await api.post('/conversations/', { title })
      const newConversation = response.data
      conversations.value.unshift(newConversation)
      return newConversation
    } catch (error) {
      console.error('创建会话失败:', error)
      throw error
    }
  }

  const selectConversation = async (conversation) => {
    currentConversation.value = conversation
    await fetchMessages(conversation.id)
  }

  const fetchMessages = async (conversationId) => {
    try {
      const response = await api.get(`/messages/conversation/${conversationId}`)
      messages.value = response.data.messages
    } catch (error) {
      console.error('获取消息失败:', error)
    }
  }

  const sendMessage = async (content, enableSearch = false, enableThinking = false) => {
    if (!content.trim()) return

    const messageData = {
      content: content.trim(),
      enable_search: enableSearch,
      enable_thinking: enableThinking
    }

    // 如果有当前会话，添加到现有会话
    if (currentConversation.value) {
      messageData.conversation_id = currentConversation.value.id
    }

    try {
      const response = await api.post('/messages/send', messageData, {
        responseType: 'stream'
      })

      return response.data
    } catch (error) {
      console.error('发送消息失败:', error)
      throw error
    }
  }

  const deleteConversation = async (conversationId) => {
    try {
      await api.delete(`/conversations/${conversationId}`)
      conversations.value = conversations.value.filter(
        conv => conv.id !== conversationId
      )
      
      if (currentConversation.value?.id === conversationId) {
        currentConversation.value = null
        messages.value = []
      }
    } catch (error) {
      console.error('删除会话失败:', error)
      throw error
    }
  }

  return {
    conversations,
    currentConversation,
    messages,
    loading,
    currentMessages,
    fetchConversations,
    createConversation,
    selectConversation,
    fetchMessages,
    sendMessage,
    deleteConversation
  }
})
