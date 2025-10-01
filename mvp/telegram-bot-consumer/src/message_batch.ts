// Minimal type for Cloudflare Queue MessageBatch for MVP
export interface MessageBatch<T> {
  messages: Array<{
    body: T;
    ack: () => void;
    retry: () => void;
  }>;
}
