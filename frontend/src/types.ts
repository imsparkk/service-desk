export type Role = 'user' | 'performer' | 'admin'
export type TicketStatus = 'new' | 'in_progress' | 'on_review' | 'closed' | 'rejected'
export type TicketPriority = 'low' | 'medium' | 'high' | 'critical'
export interface User { user_uuid: string; email: string; role: Role }
export interface Category { category_uuid: string; name: string }
export interface Ticket {
  ticket_uuid: string; status: TicketStatus; topic: string; description: string; priority: TicketPriority;
  created_at: string | null; updated_at: string | null; closed_at: string | null;
  performer_uuid: string | null; author_uuid: string; category_uuid: string
}
export interface TicketResponse { response_uuid: string; ticket_uuid: string; performer_uuid: string; response_text: string; created_at: string }
export interface Attachment { attachment_uuid: string; file_name: string; file_size: number; mime_type: string; created_at: string; ticket_uuid: string; author_uuid: string }
export interface HistoryItem { history_uuid: string; field_name: string; old_value: string | null; new_value: string | null; created_at: string; ticket_uuid: string; changed_by_uuid: string }
export interface AuditLog { log_uuid: string; action: string; entity_type: string; details: Record<string, unknown>; created_at: string; user_uuid: string | null }
export interface Tokens { access_token: string; refresh_token: string; token_type: string }
