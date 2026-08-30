"use client";

import type { TopicSentiment } from "@/types";
import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";

const COLORS = {
  negative: "#E11D2E",
  neutral: "#D1D5DB",
  positive: "#111111",
};

export default function SentimentDonut({
  sentiment,
}: {
  sentiment: TopicSentiment;
}) {
  const data = [
    {
      name: "Negative",
      value: sentiment.negative.percentage,
      color: COLORS.negative,
    },
    {
      name: "Neutral",
      value: sentiment.neutral.percentage,
      color: COLORS.neutral,
    },
    {
      name: "Positive",
      value: sentiment.positive.percentage,
      color: COLORS.positive,
    },
  ];

  return (
    <div className="flex items-center justify-center gap-10 py-6">
      <div className="w-48 h-48 shrink-0">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="value"
              nameKey="name"
              innerRadius={55}
              outerRadius={85}
              paddingAngle={2}
              stroke="none"
            >
              {data.map((entry) => (
                <Cell key={entry.name} fill={entry.color} />
              ))}
            </Pie>

            <Tooltip
              formatter={(value) => `${value}%`}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div className="flex flex-col gap-3 text-sm">
        {data.map((entry) => (
          <div key={entry.name} className="flex items-center gap-2">
            <span
              className="w-3 h-3 rounded-full shrink-0"
              style={{ backgroundColor: entry.color }}
            />

            <span className="font-medium">
              {entry.name}
            </span>

            <span className="text-muted">
              {entry.value}%
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}