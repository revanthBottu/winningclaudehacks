import { useState, useRef, useEffect } from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { ChatCircle, PaperPlaneRight, X, Sparkle } from '@phosphor-icons/react'
import type { AnalyticsData } from '@/lib/types'
import { motion, AnimatePresence } from 'framer-motion'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

interface AnalyticsChatbotProps {
  data: AnalyticsData
  inline?: boolean
}

export function AnalyticsChatbot({ data, inline = false }: AnalyticsChatbotProps) {
  const [isOpen, setIsOpen] = useState(inline ? true : false)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, isLoading])

  useEffect(() => {
    if (isOpen && messages.length === 0) {
      setMessages([
        {
          id: '1',
          role: 'assistant',
          content: `Hi! I'm your analytics assistant. I can help you understand the market data, summaries, and insights for "${data.event.question}". Ask me anything about the predictions, entities, timeline, or market trends!`,
          timestamp: new Date()
        }
      ])
    }
  }, [isOpen, data.event.question, messages.length])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input.trim(),
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const contextData = {
        event: data.event,
        entities: data.entities.map(e => ({
          name: e.name,
          role: e.role,
          mentionCount: e.mentionCount,
          sentiment: e.sentiment,
          highlight: e.recentHighlight
        })),
        summary: data.summary,
        recentTimeline: data.timeline.slice(0, 5)
      }

      const promptText = `You are a helpful analytics assistant for a prediction market dashboard. 

Context about the current market event:
${JSON.stringify(contextData, null, 2)}

User question: ${userMessage.content}

Provide a clear, concise, and helpful answer based on the data provided. Be conversational and explain any market terminology or insights in an accessible way. If the user asks about specific numbers, entities, or trends, reference the exact data from the context.`

      const response = await window.spark.llm(promptText, 'gpt-4o-mini')

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response,
        timestamp: new Date()
      }

      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your question. Please try again.',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const suggestedQuestions = [
    "What's the main takeaway from this analysis?",
    "Explain the current market trend",
    "Who are the key figures?",
    "What are the risks or caveats?"
  ]

  if (!isOpen && !inline) {
    return (
      <motion.div
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        className="fixed bottom-6 right-6 z-50"
      >
        <Button
          size="lg"
          onClick={() => setIsOpen(true)}
          className="rounded-full h-14 w-14 shadow-lg hover:shadow-xl transition-shadow"
        >
          <ChatCircle size={24} weight="duotone" />
        </Button>
      </motion.div>
    )
  }

  return (
    <motion.div
      initial={{ scale: 0.9, opacity: 0, y: 20 }}
      animate={{ scale: 1, opacity: 1, y: 0 }}
      exit={{ scale: 0.9, opacity: 0, y: 20 }}
      className={inline ? "h-full" : "fixed bottom-6 right-6 z-50 w-96 max-w-[calc(100vw-3rem)]"}
    >
      <Card className={`flex flex-col ${inline ? "h-full" : "h-[600px] max-h-[calc(100vh-3rem)]"} shadow-2xl`}>
        <div className="flex items-center justify-between p-4 border-b border-border bg-accent/5">
          <div className="flex items-center gap-2">
            <Sparkle size={20} weight="duotone" className="text-accent" />
            <h3 className="font-semibold text-foreground font-data">Analytics Assistant</h3>
          </div>
          {!inline && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsOpen(false)}
              className="h-8 w-8 p-0"
            >
              <X size={16} />
            </Button>
          )}
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          <div className="space-y-4">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[85%] rounded-lg px-4 py-2.5 ${
                    message.role === 'user'
                      ? 'bg-primary text-primary-foreground'
                      : 'bg-muted text-foreground'
                  }`}
                >
                  <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div className="flex justify-start">
                <div className="max-w-[85%] rounded-lg px-4 py-2.5 bg-muted">
                  <div className="flex items-center gap-2">
                    <div className="flex gap-1">
                      <span className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                      <span className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                      <span className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                    </div>
                  </div>
                </div>
              </div>
            )}

            {messages.length === 1 && !isLoading && (
              <div className="space-y-2">
                <p className="text-xs text-muted-foreground font-data">Suggested questions:</p>
                {suggestedQuestions.map((question, index) => (
                  <button
                    key={index}
                    onClick={() => setInput(question)}
                    className="w-full text-left"
                  >
                    <Badge
                      variant="outline"
                      className="w-full justify-start text-xs py-2 px-3 cursor-pointer hover:bg-accent/10 hover:border-accent/30 transition-colors"
                    >
                      {question}
                    </Badge>
                  </button>
                ))}
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        </div>

        <div className="p-4 border-t border-border">
          <form onSubmit={handleSubmit} className="flex gap-2">
            <Input
              id="chat-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about the market data..."
              disabled={isLoading}
              className="flex-1"
            />
            <Button
              type="submit"
              size="icon"
              disabled={!input.trim() || isLoading}
            >
              <PaperPlaneRight size={16} weight="fill" />
            </Button>
          </form>
        </div>
      </Card>
    </motion.div>
  )
}
