import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  ShieldAlert,
  ShieldCheck,
  UserCheck,
  AlertOctagon,
  RefreshCw,
  Loader2,
  Clock,
  Fingerprint,
  Lock,
  LockOpen
} from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { getSecurityOverview, listAuditLogs } from "@/lib/api";

type SecurityPageProps = {
  token: string;
  companyId: number;
  onIncidentTriggered?: () => void;
};

export function SecurityPage({ token, companyId, onIncidentTriggered }: SecurityPageProps) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [overview, setOverview] = useState<any>(null);
  const [logs, setLogs] = useState<any[]>([]);

  const fetchSecurity = async () => {
    setLoading(true);
    setError(null);
    try {
      const secOverview = await getSecurityOverview(token, companyId);
      const auditTrail = await listAuditLogs(token, companyId, 50);
      setOverview(secOverview);
      setLogs(auditTrail);
    } catch (err: any) {
      setError(err.message || "Failed to fetch security posture logs.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSecurity();
  }, [companyId]);

  const getRiskLabel = (score: number) => {
    if (score <= 30) return { text: "LOW RISK", color: "text-emerald-500 bg-emerald-50 border-emerald-200" };
    if (score <= 60) return { text: "MEDIUM RISK", color: "text-amber-500 bg-amber-50 border-amber-200" };
    return { text: "HIGH THREAT LEVEL", color: "text-red-500 bg-red-50 border-red-200" };
  };

  const getRiskDialColor = (score: number) => {
    if (score <= 30) return "bg-emerald-500";
    if (score <= 60) return "bg-amber-500";
    return "bg-red-500";
  };

  if (loading) {
    return (
      <div className="flex h-96 flex-col items-center justify-center space-y-4">
        <Loader2 className="h-8 w-8 text-blue-500 animate-spin" />
        <p className="text-sm font-semibold text-slate-400 animate-pulse">Scanning compliance posture and audit trails...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 text-center space-y-3 bg-red-500/10 border border-red-500/20 text-red-200 rounded-xl">
        <ShieldAlert className="h-10 w-10 mx-auto" />
        <h3 className="font-bold">Security Module Error</h3>
        <p className="text-sm max-w-md mx-auto">{error}</p>
        <Button onClick={fetchSecurity} variant="outline" className="border-red-500/30 hover:bg-red-500/20">
          Retry Scan
        </Button>
      </div>
    );
  }

  const monitoring = overview?.monitoring || { system_health: 100, risk_score: 0, threat_count: 0, active_alerts: 0 };
  const activity = overview?.activity || { active_users: 0, failed_logins: 0, suspicious_actions: 0, recent_events: 0 };
  const alerts = overview?.alerts || [];
  const risk = getRiskLabel(monitoring.risk_score);

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-black text-slate-900">Security Operations Console</h2>
          <p className="text-xs text-slate-500 mt-1">Live threat mitigation, risk indexes, and session audit streams.</p>
        </div>
        <Button onClick={fetchSecurity} variant="outline" size="sm" className="h-9 gap-1.5 font-bold shadow-sm">
          <RefreshCw className="h-3.5 w-3.5" /> Scan Posture
        </Button>
      </div>

      {/* Primary KPI Grid */}
      <div className="grid gap-4 md:grid-cols-4">
        {[
          { label: "Active User Sessions", value: activity.active_users, icon: UserCheck, color: "text-blue-600 bg-blue-50" },
          { label: "Failed Auth Attempts", value: activity.failed_logins, icon: Fingerprint, color: "text-amber-600 bg-amber-50" },
          { label: "Suspicious Actions", value: activity.suspicious_actions, icon: ShieldAlert, color: "text-rose-600 bg-rose-50" },
          { label: "Threat Events Blocked", value: monitoring.threat_count, icon: AlertOctagon, color: "text-emerald-600 bg-emerald-50" }
        ].map((item, index) => (
          <Card key={index} className="border border-slate-200 shadow-sm">
            <CardContent className="p-4 flex justify-between items-center">
              <div>
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{item.label}</p>
                <p className="text-xl font-black text-slate-900 mt-1">{item.value}</p>
              </div>
              <div className={`rounded-lg p-2.5 ${item.color}`}>
                <item.icon className="h-5 w-5" />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-5 xl:grid-cols-[0.8fr_1.2fr]">
        {/* Risk Assessment Gauge */}
        <div className="space-y-5">
          <Card className="border border-slate-200 shadow-md">
            <CardHeader>
              <CardTitle className="text-sm font-black">Threat Risk Index</CardTitle>
              <CardDescription>Consolidated real-time threat levels.</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col items-center justify-center p-6 space-y-4">
              {/* Dial Progress */}
              <div className="relative flex items-center justify-center h-40 w-40">
                <svg className="absolute w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="40" stroke="#f1f5f9" strokeWidth="8" fill="transparent" />
                  <circle
                    cx="50"
                    cy="50"
                    r="40"
                    stroke={monitoring.risk_score <= 30 ? "#10b981" : monitoring.risk_score <= 60 ? "#f59e0b" : "#ef4444"}
                    strokeWidth="8"
                    fill="transparent"
                    strokeDasharray={251.2}
                    strokeDashoffset={251.2 - (251.2 * monitoring.risk_score) / 100}
                    strokeLinecap="round"
                  />
                </svg>
                <div className="flex flex-col items-center justify-center">
                  <span className="text-3xl font-black text-slate-900">{monitoring.risk_score}</span>
                  <span className="text-[9px] text-slate-400 font-bold uppercase mt-0.5">SCORE / 100</span>
                </div>
              </div>

              {/* Threat Label */}
              <div className={`border rounded-lg px-4 py-1.5 text-xs font-bold ${risk.color}`}>
                {risk.text}
              </div>
            </CardContent>
          </Card>

          {/* Active Alerts List */}
          <Card className="border border-slate-200 shadow-md">
            <CardHeader>
              <CardTitle className="text-sm font-black">Operational Security Warnings</CardTitle>
              <CardDescription>Live threat patterns generated by the Security Agent.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3 max-h-[300px] overflow-y-auto pr-1">
              {alerts.length === 0 ? (
                <div className="p-4 border border-dashed text-center rounded-lg text-xs font-semibold text-slate-400">
                  No active warnings detected. Posture is healthy.
                </div>
              ) : (
                alerts.map((alert: any, idx: number) => (
                  <div key={idx} className="flex items-start gap-3 rounded-lg border border-slate-100 bg-white p-3 hover:border-red-200 transition shadow-sm">
                    <ShieldAlert className="h-4.5 w-4.5 text-red-500 shrink-0 mt-0.5" />
                    <div>
                      <p className="text-xs font-bold text-slate-800">{alert.message}</p>
                      <div className="flex gap-2 items-center mt-1.5">
                        <Badge variant="secondary" className="text-[8px] px-1 bg-slate-50 uppercase tracking-wider font-bold">
                          {alert.module}
                        </Badge>
                        <span className="text-[9px] text-red-500 font-bold uppercase">{alert.severity}</span>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>

        {/* Security Audit Trail Logs */}
        <Card className="border border-slate-200 shadow-md">
          <CardHeader>
            <CardTitle className="text-sm font-black">Audit Analytics Feed</CardTitle>
            <CardDescription>Validated record of database transactions and access challenges.</CardDescription>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="bg-slate-50 uppercase font-black text-slate-500 border-b border-slate-150">
                    <th className="p-3">Action</th>
                    <th className="p-3">Module</th>
                    <th className="p-3">Status</th>
                    <th className="p-3">Origin IP</th>
                    <th className="p-3">Timestamp</th>
                  </tr>
                </thead>
                <tbody>
                  {logs.map((log: any) => (
                    <tr key={log.log_id} className="border-b hover:bg-slate-50 transition">
                      <td className="p-3 font-bold text-slate-800">{log.action.replace(/_/g, " ").toUpperCase()}</td>
                      <td className="p-3 text-slate-500 font-medium">
                        <Badge variant="outline" className="text-[9px] uppercase tracking-wider">
                          {log.module}
                        </Badge>
                      </td>
                      <td className="p-3">
                        <Badge variant={log.status === "success" ? "success" : "danger"}>
                          {log.status}
                        </Badge>
                      </td>
                      <td className="p-3 text-slate-500 font-bold">{log.ip_address || "127.0.0.1"}</td>
                      <td className="p-3 text-slate-400 font-medium">{new Date(log.timestamp).toLocaleTimeString()}</td>
                    </tr>
                  ))}
                  {logs.length === 0 && (
                    <tr>
                      <td colSpan={5} className="p-8 text-center text-slate-400 font-semibold">
                        No audit transactions registered.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
