import type {
  Category,
  DataSourceStatus,
  Story,
  TopicConfidence,
  TopicDemographics,
  TopicDrivers,
  TopicInsight,
  TopicOverview,
  TopicPlatforms,
  TopicSentiment,
  TopicVoices,
  TrendingTopic,
} from "@/types";

const API_BASE_URL =
  typeof window === "undefined"
    ? process.env.API_INTERNAL_URL || "http://backend:8000/api/v1"
    : process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function getJson<T>(path: string, revalidateSeconds = 0): Promise<T> {
  const url = `${API_BASE_URL}${path}`;
  const res = await fetch(url, {
    next: revalidateSeconds > 0 ? { revalidate: revalidateSeconds } : undefined,
    cache: revalidateSeconds > 0 ? undefined : "no-store",
  });
  if (!res.ok) {
    throw new ApiError(`Request to ${path} failed with ${res.status}`, res.status);
  }
  return res.json() as Promise<T>;
}

export const trendService = {
  getTrendingTopics: () => getJson<TrendingTopic[]>("/trends", 15),
  getStories: () => getJson<Story[]>("/stories", 15),
  getCategories: () => getJson<Category[]>("/categories", 60),
};

export const topicService = {
  getOverview: (topicId: string) => getJson<TopicOverview>(`/topics/${topicId}`, 10),
  getSentiment: (topicId: string) => getJson<TopicSentiment>(`/topics/${topicId}/sentiment`, 10),
  getInsight: (topicId: string) => getJson<TopicInsight>(`/topics/${topicId}/insight`, 10),
  getDemographics: (topicId: string) => getJson<TopicDemographics>(`/topics/${topicId}/demographics`, 30),
  getDrivers: (topicId: string) => getJson<TopicDrivers>(`/topics/${topicId}/drivers`, 15),
  getPlatforms: (topicId: string) => getJson<TopicPlatforms>(`/topics/${topicId}/platforms`, 30),
  getVoices: (topicId: string) => getJson<TopicVoices>(`/topics/${topicId}/voices`, 30),
  getConfidence: (topicId: string) => getJson<TopicConfidence>(`/topics/${topicId}/confidence`, 30),
};

export const statusService = {
  getSourceStatus: () => getJson<DataSourceStatus[]>("/status/sources", 30),
};

export { ApiError };
