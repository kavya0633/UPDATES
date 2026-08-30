// These interfaces mirror backend/app/schemas/topic.py exactly.
// The frontend never invents shapes of its own -- it consumes the API contract.

export type DataMode = "mock" | "replay" | "live";

export interface TrendingTopic {
  id: string;
  slug: string;
  title: string;
  category: string;
  conversation_count: number;
  sentiment_negative_pct: number;
  trend_status: "RISING" | "STABLE" | "DECLINING" | "EMERGING";
  updated_minutes_ago: number;
  data_mode: DataMode;
}

export interface Story {
  id: string;
  slug: string;
  title: string;
  category: string;
  summary: string;
  conversation_count: number;
  updated_minutes_ago: number;
}

export interface Category {
  name: string;
  slug: string;
  topic_count: number;
}

export interface TopicOverview {
  id: string;
  slug: string;
  title: string;
  subtitle: string;
  category: string;
  is_live: boolean;
  total_conversations: number;
  updated_minutes_ago: number;
  data_mode: DataMode;
}

export interface SentimentBucket {
  percentage: number;
  count: number;
}

export interface TopicSentiment {
  negative: SentimentBucket;
  neutral: SentimentBucket;
  positive: SentimentBucket;
  change_6h: number;
  model_confidence: number;
  model_name: string;
  model_version: string;
}

export interface TopicInsight {
  summary: string;
  drivers: string[];
  notable_changes: string[];
  caveats: string[];
  generated_by: string;
}

export type SourceType = "observed" | "platform_aggregate" | "inferred" | "unavailable";

export interface DemographicSignal {
  dimension: string;
  category?: string | null;
  value?: number | null;
  source_type: SourceType;
  confidence?: number | null;
  sample_size?: number | null;
  availability: "available" | "limited";
  reason?: string | null;
}

export interface TopicDemographics {
  geography: DemographicSignal[];
  language: DemographicSignal[];
  age: DemographicSignal[];
  gender: DemographicSignal[];
  key_topics: string[];
  platforms: DemographicSignal[];
}

export interface Driver {
  name: string;
  volume: number;
  growth: number;
  status: "TOP_CONCERN" | "RISING" | "STABLE" | "DECLINING" | "EMERGING";
  sentiment_lean: string;
}

export interface TopicDrivers {
  topics: Driver[];
}

export interface PlatformShare {
  platform: string;
  percentage: number;
  conversation_count: number;
  leading: boolean;
}

export interface TopicPlatforms {
  platforms: PlatformShare[];
}

export interface Voice {
  category: "supporting" | "concerned" | "questioning";
  text: string;
  platform: string;
  display_author: string;
  sentiment_label: string;
  engagement: number;
  timestamp: string;
}

export interface TopicVoices {
  voices: Voice[];
}

export interface ConfidenceFactor {
  name: string;
  score: number;
  explanation: string;
}

export interface TopicConfidence {
  overall: "HIGH" | "MEDIUM" | "LOW";
  score: number;
  sources_analysed: number;
  total_conversations: number;
  unique_authors: number;
  last_updated_minutes_ago: number;
  sentiment_confidence: number;
  topic_confidence: number;
  demographic_coverage: number;
  factors: ConfidenceFactor[];
}

export interface DataSourceStatus {
  platform: string;
  status: string;
  source_type: string;
  records_collected: number;
}
