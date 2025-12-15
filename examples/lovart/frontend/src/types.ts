export type LovartMessage = {
  role: string;
  content: string;
};

export type PlanStep = {
  task: string;
  description: string;
  options?: string[];
};

export type LovartState = {
  messages?: LovartMessage[];
  router_decision?: Record<string, unknown>;
  vi_plan?: PlanStep[];
  generated_assets?: string[];
  user_intent?: string | null;
};

export type InterruptPayload = {
  question: string;
  options?: string[];
};
