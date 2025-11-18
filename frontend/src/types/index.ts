export interface BESSData {
  id: number;
  timestamp: string;
  bmu1_total_current: number | null;
  soc: number | null;
  sbmu5_current: number | null;
  sbmu7_current: number | null;
  sbmu11_current: number | null;
  sbmu12_current: number | null;
}

export interface WarningData {
  id: number;
  timestamp: string;
  soc: number | null;
  voltage_deviation: number | null;
  warning_triggered: number;
  rack_current: number | null;
  rack_avg_temp: number | null;
}

export interface HealthStatus {
  status: string;
  timestamp: string;
  version: string;
  environment: string;
}

export interface DependencyHealth {
  healthy: boolean;
  latency_ms?: number;
  error?: string;
}

export interface DetailedHealthStatus extends HealthStatus {
  dependencies: {
    postgres: DependencyHealth;
    qdrant: DependencyHealth;
    redis: DependencyHealth;
    openai: DependencyHealth;
  };
}

export interface DataStats {
  total_records: number;
  date_range: {
    min: string | null;
    max: string | null;
  };
  soc_range?: {
    min: number | null;
    max: number | null;
  };
}

export interface WarningAnalysis {
  soc_bin: string;
  warning_count: number;
  percentage: number;
}

export interface DailyWarnings {
  date: string;
  warning_count: number;
}

export interface AnomalyResult {
  timestamp: string;
  soc: number;
  current: number;
  issue: string;
  severity: string;
}
