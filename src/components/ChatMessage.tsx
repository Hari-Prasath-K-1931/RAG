interface ChatMessageProps {
  role: "user" | "assistant";
  content: string;
}

export default function ChatMessage({ role, content }: ChatMessageProps) {
  return (
    <div className={`message ${role === "assistant" ? "assistant" : "user"}`}>
      <div className="message-bubble">
        <p>{content}</p>
      </div>
    </div>
  );
}
