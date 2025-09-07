import { CloudflareServerConnector, MessageChannel } from "@telegram/mcp-server-cloudflare";

export class McpService {
    private connector: CloudflareServerConnector;
    private channel: MessageChannel;

    constructor() {
        // Initialize the MCP server connector
        this.connector = new CloudflareServerConnector({
            // Default MCP server options
            // Override these in environment variables if needed
            host: "localhost",
            port: 8080,
            secure: false
        });

        // Create a message channel
        this.channel = this.connector.createChannel();
    }

    async getStatus(): Promise<string> {
        try {
            const isConnected = await this.connector.isConnected();
            return isConnected ? 'Connected' : 'Disconnected';
        } catch (error) {
            console.error('Error checking MCP server status:', error);
            throw error;
        }
    }

    async sendMessage(message: any): Promise<void> {
        try {
            await this.channel.send(message);
        } catch (error) {
            console.error('Error sending message through MCP:', error);
            throw error;
        }
    }

    async closeConnection(): Promise<void> {
        try {
            await this.connector.disconnect();
        } catch (error) {
            console.error('Error closing MCP connection:', error);
            throw error;
        }
    }
}
