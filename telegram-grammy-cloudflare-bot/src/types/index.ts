declare global {
    const BOT_TOKEN: string;
}

export type Update = {
    update_id: number;
    message?: Message;
    // Add other fields as necessary
};

export type Message = {
    message_id: number;
    from?: User;
    chat: Chat;
    date: number;
    text?: string;
    // Add other fields as necessary
};

export type User = {
    id: number;
    is_bot: boolean;
    first_name: string;
    last_name?: string;
    username?: string;
    language_code?: string;
};

export type Chat = {
    id: number;
    first_name?: string;
    last_name?: string;
    username?: string;
    type: string; // e.g., "private", "group", "supergroup", "channel"
};