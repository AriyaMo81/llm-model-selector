export interface ModelSpec {
  name: string;
  kind: "local" | "cloud";
  context_window: number;
  min_ram_gb: number;
  price_in: number;
  price_out: number;
  strengths: Record<string, number>;
}

export interface UserNeeds {
  task: string;
  privacy: string;
  ram_gb: number;
  requests: number;
  input_tokens: number;
  output_tokens: number;
  budget: number;
}

export interface Recommendation {
  model: ModelSpec;
  score: number;
  monthly_cost: number;
  pros: string[];
  limits: string[];
  breakdown: Record<string, number>;
}

export interface OllamaStatus {
  available: boolean;
  models: string[];
  message: string;
}