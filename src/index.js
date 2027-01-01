
import { McpAgent } from "agents/mcp";
import { z } from "zod";

export class TradingViewMCP extends McpAgent {
  server = {
    name: "TradingView Market Data",
    version: "1.0.0"
  };

  async init() {
    this.server.tool(
      "get_quote",
      "Get the latest available market quote.",
      {
        symbol: z.string()
      },
      async ({ symbol }) => {
        const key = this.env.TWELVE_DATA_API_KEY;

        if (!key) {
          return {
            content: [{ type: "text", text: "API key is missing." }],
            isError: true
          };
        }

        const url = new URL("https://api.twelvedata.com/quote");
        url.searchParams.set("symbol", symbol);
        url.searchParams.set("apikey", key);

        const response = await fetch(url);
        const data = await response.json();

        return {
          content: [{
            type: "text",
            text: JSON.stringify(data)
          }]
        };
      }
    );
  }
}

export default {
  async fetch(request, env) {
    return TradingViewMCP.serve("/mcp").fetch(request, env);
  }
};
