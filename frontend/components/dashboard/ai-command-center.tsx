import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Sparkles,
  Send,
  Loader2,
  TrendingUp,
  AlertTriangle,
  Brain,
  CheckCircle,
  Clock,
  ArrowRight,
  TrendingDown
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { queryCommand } from "@/lib/api";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  BarChart,
  Bar,
  LineChart,
  Line
} from "recharts";

type AICommandCenterProps = {
  token: string;
  companyId: number;
  currentUser: any;
  onTriggerUpdate?: () => void;
};

export function AICommandCenter({ token, companyId, currentUser, onTriggerUpdate }: AICommandCenterProps) {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);

  const presets = [
    { label: "Why are sales down?", query: "Why are sales down?" },
    { label: "Show top risks", query: "Show top risks" },
    { label: "Forecast revenue", query: "Forecast next month revenue" },
    { label: "Analyze productivity", query: "Analyze productivity" },
    { label: "Check HR health", query: "Check HR health" },
    { label: "Generate weekly summary", query: "Generate weekly summary" }
  ];

  const handleQuery = async (searchQuery: string) => {
    if (!searchQuery.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const response = await queryCommand(token, {
        company_id: companyId,
        query: searchQuery,
        include_charts: true
      });
      setResult(response);
      if (onTriggerUpdate) {
        onTriggerUpdate();
      }
    } catch (err: any) {
      setError(err.message || "Failed to process query.");
    } finally {
      setLoading(false);
    }
  };

  const getAlertIcon = (type: string) => {
    switch (type) {
      case "critical": return <AlertTriangle className="h-4 w-4 text-red-500" />;
      case "warning": return <AlertTriangle className="h-4 w-4 text-amber-500" />;
      default: return <CheckCircle className="h-4 w-4 text-emerald-500" />;
    }
  };

  return (
    <div className="grid gap-5 xl:grid-cols-[1.1fr_0.9fr]">
      {/* Search Console */}
      <Card className="overflow-hidden border-slate-900 bg-slate-950 text-white shadow-xl">
        <CardHeader className="border-b border-white/5 pb-6">
          <Badge className="w-fit bg-blue-500/10 text-blue-200 border-blue-500/20">NL Query Orchestration</Badge>
          <CardTitle className="text-2xl font-black mt-2">Ask the operating system</CardTitle>
          <CardDescription className="text-slate-400">
            Query the corporate neural net. Triggers Finance, HR, Risk, and Security agents.
          </CardDescription>
        </CardHeader>
        <CardContent className="pt-6 space-y-6">
          {/* Input box */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleQuery(query);
            }}
            className="flex gap-2"
          >
            <div className="relative flex-1">
              <Input
                placeholder="Ask about sales, productivity, risks, HR or run forecasts..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                className="h-12 bg-white/[0.06] border-white/10 text-white pl-4 pr-12 rounded-lg placeholder-slate-400 focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
              />
              <Brain className="absolute right-4 top-1/2 -translate-y-1/2 h-5 w-5 text-slate-500" />
            </div>
            <Button
              type="submit"
              disabled={loading || !query.trim()}
              className="h-12 bg-blue-600 hover:bg-blue-700 text-white px-5 rounded-lg font-bold"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
            </Button>
          </form>

          {/* Quick presets */}
          <div className="space-y-2">
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Suggested Queries</p>
            <div className="flex flex-wrap gap-2">
              {presets.map((preset) => (
                <button
                  key={preset.label}
                  onClick={() => {
                    setQuery(preset.query);
                    handleQuery(preset.query);
                  }}
                  disabled={loading}
                  className="text-xs bg-white/[0.06] hover:bg-white/10 border border-white/10 text-slate-300 hover:text-white px-3 py-2 rounded-lg transition font-medium text-left"
                >
                  {preset.label}
                </button>
              ))}
            </div>
          </div>

          {/* Error Alert */}
          {error && (
            <div className="p-4 bg-red-500/10 border border-red-500/20 text-red-200 rounded-lg text-sm font-semibold">
              {error}
            </div>
          )}

          {/* Loading Placeholder */}
          {loading && (
            <div className="flex flex-col items-center justify-center py-16 space-y-4">
              <Loader2 className="h-8 w-8 text-blue-500 animate-spin" />
              <p className="text-sm font-medium text-slate-400 animate-pulse">Running analytical agent queries...</p>
            </div>
          )}

          {/* Response text */}
          <AnimatePresence mode="wait">
            {!loading && result && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="space-y-4"
              >
                <div className="bg-white rounded-xl p-5 text-slate-900 shadow-lg border border-slate-200">
                  <div className="flex items-center gap-2 text-sm font-bold text-blue-700 mb-3">
                    <Sparkles className="h-4 w-4" />
                    Neural Net Analysis
                  </div>
                  <p className="text-sm leading-6 text-slate-700 whitespace-pre-line font-medium">
                    {result.answer || result.response}
                  </p>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </CardContent>
      </Card>

      {/* Analytics Visualization Panel */}
      <div className="space-y-5">
        <AnimatePresence mode="wait">
          {result && !loading ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="space-y-5"
            >
              {/* Dynamic Charts rendering */}
              {result.charts && result.charts.length > 0 && (
                <Card className="border border-slate-200 shadow-md">
                  <CardHeader>
                    <CardTitle className="text-base font-black">Agent Visualizations</CardTitle>
                    <CardDescription>Telemetry trends parsed by the Analytics Engine.</CardDescription>
                  </CardHeader>
                  <CardContent className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      {result.focus === "finance" || result.focus === "sales" ? (
                        <AreaChart data={result.charts}>
                          <defs>
                            <linearGradient id="queryRev" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                              <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                          <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} />
                          <YAxis stroke="#94a3b8" fontSize={11} />
                          <Tooltip />
                          <Area type="monotone" dataKey="value" stroke="#3b82f6" fill="url(#queryRev)" strokeWidth={2.5} />
                        </AreaChart>
                      ) : result.focus === "productivity" || result.focus === "tasks" ? (
                        <BarChart data={result.charts}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                          <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} />
                          <YAxis stroke="#94a3b8" fontSize={11} />
                          <Tooltip />
                          <Bar dataKey="value" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                        </BarChart>
                      ) : (
                        <LineChart data={result.charts}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                          <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} />
                          <YAxis stroke="#94a3b8" fontSize={11} />
                          <Tooltip />
                          <Line type="monotone" dataKey="value" stroke="#10b981" strokeWidth={2.5} />
                        </LineChart>
                      )}
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              )}

              {/* Forecast Projections Matrix */}
              {result.forecast && (
                <Card className="border border-slate-200 shadow-md">
                  <CardHeader>
                    <CardTitle className="text-base font-black">Deterministic Projections</CardTitle>
                    <CardDescription>Expected growth vectors modeled over 30 days.</CardDescription>
                  </CardHeader>
                  <CardContent className="grid grid-cols-2 gap-3">
                    <div className="rounded-lg border bg-slate-50 p-3">
                      <p className="text-xs text-slate-400 font-bold uppercase tracking-wider">Basis Value</p>
                      <p className="mt-1 text-lg font-black text-slate-900">
                        {typeof result.forecast.basis === "number" ? `$${result.forecast.basis.toLocaleString()}` : result.forecast.basis}
                      </p>
                    </div>
                    <div className="rounded-lg border bg-slate-50 p-3">
                      <p className="text-xs text-slate-400 font-bold uppercase tracking-wider">Projections Growth</p>
                      <div className="mt-1 flex items-center gap-1.5 font-black text-slate-900">
                        <TrendingUp className="h-4 w-4 text-emerald-500" />
                        {result.forecast.projected_growth || "N/A"}
                      </div>
                    </div>
                    <div className="rounded-lg border bg-slate-50 p-3">
                      <p className="text-xs text-slate-400 font-bold uppercase tracking-wider">Confidence Level</p>
                      <p className="mt-1 text-lg font-black text-slate-900">{result.forecast.confidence || "92%"}</p>
                    </div>
                    <div className="rounded-lg border bg-slate-50 p-3">
                      <p className="text-xs text-slate-400 font-bold uppercase tracking-wider">Target Date</p>
                      <p className="mt-1 text-lg font-black text-slate-900">{result.forecast.target_period || "30 Days"}</p>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Recommendations */}
              {result.recommendations && result.recommendations.length > 0 && (
                <Card className="border border-slate-200 shadow-md">
                  <CardHeader>
                    <CardTitle className="text-base font-black">Strategic Action Recommendations</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    {result.recommendations.map((rec: string, index: number) => (
                      <div key={index} className="flex gap-3 rounded-lg border border-slate-200 bg-white p-3 shadow-sm hover:border-blue-200 transition">
                        <div className="flex h-5 w-5 shrink-0 items-center justify-center rounded bg-blue-50 text-xs font-bold text-blue-600">
                          {index + 1}
                        </div>
                        <p className="text-xs leading-5 text-slate-700 font-semibold">{rec}</p>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              )}

              {/* System Alerts and Risks log */}
              {result.insights && result.insights.length > 0 && (
                <Card className="border border-slate-200 shadow-md">
                  <CardHeader>
                    <CardTitle className="text-base font-black">Anomalies & Insights</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-2">
                    {result.insights.map((insight: any, idx: number) => (
                      <div key={idx} className="flex items-center justify-between rounded-lg border p-3 bg-white">
                        <div className="flex items-center gap-3">
                          {getAlertIcon(insight.level)}
                          <div>
                            <p className="text-xs font-bold text-slate-800">{insight.insight}</p>
                            <p className="text-[10px] text-slate-400 mt-0.5 uppercase tracking-wider font-semibold">
                              Scope: {insight.category}
                            </p>
                          </div>
                        </div>
                        <Badge variant={insight.level === "critical" ? "danger" : insight.level === "warning" ? "warning" : "success"}>
                          {insight.level}
                        </Badge>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              )}
            </motion.div>
          ) : (
            /* Idle workspace view */
            <div className="flex h-[360px] flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 p-8 text-center bg-white/50 backdrop-blur-sm">
              <div className="rounded-full bg-blue-50 p-4 text-blue-600 shadow-inner">
                <Brain className="h-8 w-8" />
              </div>
              <h3 className="mt-4 font-black text-lg text-slate-800">Intelligence Node Idle</h3>
              <p className="mt-2 text-xs leading-5 text-muted-foreground max-w-sm font-semibold">
                Submit a query or click one of the suggested query presets to aggregate analytics, compile forecasting indices, and inspect alert telemetry.
              </p>
            </div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
