import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  TrendingUp,
  TrendingDown,
  Activity,
  Calendar,
  Users,
  DollarSign,
  AlertTriangle,
  Loader2,
  RefreshCw
} from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { getAnalytics } from "@/lib/api";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell
} from "recharts";

type AnalyticsPageProps = {
  token: string;
  companyId: number;
  role: string;
};

export function AnalyticsPage({ token, companyId, role }: AnalyticsPageProps) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<any>(null);

  const fetchTelemetry = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await getAnalytics(token, companyId);
      setData(response);
    } catch (err: any) {
      setError(err.message || "Failed to load analytics telemetry.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTelemetry();
  }, [companyId]);

  if (loading) {
    return (
      <div className="flex h-96 flex-col items-center justify-center space-y-4">
        <Loader2 className="h-8 w-8 text-blue-500 animate-spin" />
        <p className="text-sm font-semibold text-slate-400 animate-pulse">Retrieving business intelligence telemetry...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 text-center space-y-3 bg-red-500/10 border border-red-500/20 text-red-200 rounded-xl">
        <AlertTriangle className="h-10 w-10 mx-auto" />
        <h3 className="font-bold">Analytics Failure</h3>
        <p className="text-sm max-w-md mx-auto">{error}</p>
        <Button onClick={fetchTelemetry} variant="outline" className="border-red-500/30 hover:bg-red-500/20">
          Retry Reload
        </Button>
      </div>
    );
  }

  // Determine user workspace dashboard style
  const scope = data?.scope || (role.includes("CFO") ? "finance" : role.includes("HR") ? "hr" : role.includes("CEO") || role.includes("Owner") ? "ceo" : "team");

  // CEO View
  if (scope === "ceo") {
    const trend = data?.revenue_profit_trend || [];
    const stats = data?.overview || { revenue: 0, profit: 0, employees: 0, risk_score: 0 };
    return (
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl font-black text-slate-900">Executive Corporate Intel</h2>
            <p className="text-xs text-slate-500 mt-1">Consolidated analytics from verified AI agents.</p>
          </div>
          <Button onClick={fetchTelemetry} variant="outline" size="sm" className="h-9 gap-1.5 font-bold shadow-sm">
            <RefreshCw className="h-3.5 w-3.5" /> Refresh
          </Button>
        </div>

        {/* Metric Grid */}
        <div className="grid gap-4 md:grid-cols-4">
          {[
            { label: "Gross Revenue", value: stats.revenue, icon: DollarSign, delta: "+12.8%" },
            { label: "Operating Profit", value: stats.profit, icon: TrendingUp, delta: "+8.4%" },
            { label: "Headcount", value: stats.employees, icon: Users, delta: "+24 new" },
            { label: "Risk Score", value: stats.risk_score, icon: AlertTriangle, delta: "-4 pts" }
          ].map((item, idx) => (
            <Card key={idx} className="border border-slate-200 shadow-sm">
              <CardContent className="p-4 flex justify-between items-center">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{item.label}</p>
                  <p className="text-xl font-black text-slate-900 mt-1">
                    {typeof item.value === "number" && idx < 2 ? `$${item.value.toLocaleString()}` : item.value}
                  </p>
                  <span className="text-[10px] font-bold text-emerald-600 bg-emerald-50 px-1.5 py-0.5 rounded mt-1.5 inline-block">
                    {item.delta}
                  </span>
                </div>
                <div className="rounded-lg bg-blue-50 p-2.5 text-blue-600">
                  <item.icon className="h-5 w-5" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* CEO Visualizations */}
        <Card className="border border-slate-200 shadow-sm">
          <CardHeader>
            <CardTitle className="text-sm font-black">Revenue and Profit Vectors</CardTitle>
            <CardDescription>Verified financial telemetry over historical quarters.</CardDescription>
          </CardHeader>
          <CardContent className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trend}>
                <defs>
                  <linearGradient id="ceoRev" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#2563eb" stopOpacity={0.25} />
                    <stop offset="95%" stopColor="#2563eb" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="month" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip />
                <Area type="monotone" dataKey="revenue" stroke="#2563eb" fill="url(#ceoRev)" strokeWidth={2.5} name="Revenue" />
                <Line type="monotone" dataKey="profit" stroke="#7c3aed" strokeWidth={2} dot={false} name="Profit" />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>
    );
  }

  // CFO View
  if (scope === "finance") {
    const finData = data?.finance || { expenses: [], cashflow: [] };
    return (
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl font-black text-slate-900">Finance & Cost Analytics</h2>
            <p className="text-xs text-slate-500 mt-1">Variance indices, controllable spend, and forecast margins.</p>
          </div>
          <Button onClick={fetchTelemetry} variant="outline" size="sm" className="h-9 gap-1.5 font-bold shadow-sm">
            <RefreshCw className="h-3.5 w-3.5" /> Refresh
          </Button>
        </div>

        <div className="grid gap-5 xl:grid-cols-2">
          {/* Expenses Chart */}
          <Card className="border border-slate-200 shadow-sm">
            <CardHeader>
              <CardTitle className="text-sm font-black">Departmental Expense Distribution</CardTitle>
            </CardHeader>
            <CardContent className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={finData.expenses}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="month" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} />
                  <Tooltip />
                  <Bar dataKey="expenses" fill="#f59e0b" radius={[4, 4, 0, 0]} name="Expenses" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          {/* Cashflow Chart */}
          <Card className="border border-slate-200 shadow-sm">
            <CardHeader>
              <CardTitle className="text-sm font-black">Cash Flow Projections</CardTitle>
            </CardHeader>
            <CardContent className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={finData.cashflow || finData.expenses}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="month" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} />
                  <Tooltip />
                  <Line type="monotone" dataKey="revenue" stroke="#3b82f6" strokeWidth={2.5} name="Revenue" />
                  <Line type="monotone" dataKey="expenses" stroke="#f59e0b" strokeWidth={2.5} name="Expenses" />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  // HR View
  if (scope === "hr") {
    const hrData = data?.hr || { attendance: [], hiring: [] };
    const attendanceColors = ["#3b82f6", "#8b5cf6", "#10b981", "#f59e0b"];

    return (
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl font-black text-slate-900">Workforce & HR Diagnostics</h2>
            <p className="text-xs text-slate-500 mt-1">Hiring progression pipeline, candidate counts, and presence mix.</p>
          </div>
          <Button onClick={fetchTelemetry} variant="outline" size="sm" className="h-9 gap-1.5 font-bold shadow-sm">
            <RefreshCw className="h-3.5 w-3.5" /> Refresh
          </Button>
        </div>

        <div className="grid gap-5 xl:grid-cols-2">
          {/* Attendance Pie Chart */}
          <Card className="border border-slate-200 shadow-sm">
            <CardHeader>
              <CardTitle className="text-sm font-black">Attendance Presence Mix</CardTitle>
            </CardHeader>
            <CardContent className="h-72 flex justify-center items-center">
              <div className="w-full h-full relative">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={hrData.attendance.length > 0 ? hrData.attendance : [{ name: "Present", value: 62 }, { name: "Remote", value: 24 }, { name: "Leave", value: 10 }, { name: "Absent", value: 4 }]}
                      dataKey="value"
                      innerRadius={65}
                      outerRadius={95}
                      paddingAngle={4}
                    >
                      {attendanceColors.map((color, i) => (
                        <Cell key={i} fill={color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                  <span className="text-xs text-slate-400 font-bold uppercase">Presence</span>
                  <span className="text-lg font-black text-slate-900">94.2%</span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Hiring Pipeline Bar Chart */}
          <Card className="border border-slate-200 shadow-sm">
            <CardHeader>
              <CardTitle className="text-sm font-black">Hiring Pipeline Funnel</CardTitle>
            </CardHeader>
            <CardContent className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={hrData.hiring.length > 0 ? hrData.hiring : [{ name: "Applied", value: 420 }, { name: "Screen", value: 128 }, { name: "Interview", value: 46 }, { name: "Offer", value: 11 }]}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#8b5cf6" radius={[4, 4, 0, 0]} name="Candidates" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  // Fallback / Team View
  const taskTrend = data?.tasks || [];
  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-black text-slate-900">Task Productivity & Delivery</h2>
          <p className="text-xs text-slate-500 mt-1">Workflow completion stats and execution volume tracking.</p>
        </div>
        <Button onClick={fetchTelemetry} variant="outline" size="sm" className="h-9 gap-1.5 font-bold shadow-sm">
          <RefreshCw className="h-3.5 w-3.5" /> Refresh
        </Button>
      </div>

      <Card className="border border-slate-200 shadow-sm">
        <CardHeader>
          <CardTitle className="text-sm font-black">Productivity Metrics</CardTitle>
          <CardDescription>Visualizing completed task volumes vs total assignments.</CardDescription>
        </CardHeader>
        <CardContent className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={taskTrend.length > 0 ? taskTrend : [{ label: "Week 1", completed: 18, total: 24 }, { label: "Week 2", completed: 22, total: 28 }, { label: "Week 3", completed: 15, total: 20 }]}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip />
              <Bar dataKey="completed" fill="#10b981" radius={[4, 4, 0, 0]} name="Completed" />
              <Bar dataKey="total" fill="#e2e8f0" radius={[4, 4, 0, 0]} name="Total Tasks" />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  );
}
