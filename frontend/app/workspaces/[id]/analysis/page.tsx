"use client"

import { useState, useEffect } from "react"
import { useParams } from "next/navigation"
import api from "@/lib/api"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

interface FeatureStatus {
  id: string
  feature_id: string
  feature_name: string
  section: string | null
  priority: string | null
  status: "IMPLEMENTED" | "PARTIAL" | "NOT_FOUND" | "UNKNOWN"
  evidence: Array<{ path: string; summary: string }>
  notes: string | null
  created_at: string
}

interface AnalysisData {
  analysis_run: {
    id: string
    version: number
    status: string
    created_at: string
  }
  overview: {
    total_features: number
    implemented: number
    partial: number
    not_found: number
    unknown: number
  }
  features: FeatureStatus[]
}

export default function AnalysisPage() {
  const params = useParams()
  const workspaceId = params.id as string
  const [analysis, setAnalysis] = useState<AnalysisData | null>(null)
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [expandedFeatures, setExpandedFeatures] = useState<Set<string>>(new Set())

  useEffect(() => {
    loadAnalysis()
  }, [])

  const loadAnalysis = async () => {
    try {
      const response = await api.get(`/api/v1/workspaces/${workspaceId}/analysis/current`)
      setAnalysis(response.data)
    } catch (err: any) {
      if (err.response?.status === 404) {
        setAnalysis(null)
      }
    } finally {
      setLoading(false)
    }
  }

  const handleRunAnalysis = async () => {
    setRunning(true)
    try {
      await api.post(`/api/v1/workspaces/${workspaceId}/analysis/run`, {})
      setTimeout(() => {
        loadAnalysis()
        setRunning(false)
      }, 2000)
    } catch (err: any) {
      console.error("Failed to run analysis", err)
      setRunning(false)
    }
  }

  const handleRerunFeature = async (featureId: string) => {
    try {
      await api.post(`/api/v1/workspaces/${workspaceId}/analysis/features/${featureId}/rerun`, {})
      setTimeout(loadAnalysis, 2000)
    } catch (err: any) {
      console.error("Failed to rerun feature analysis", err)
    }
  }

  const handleDeleteAnalysis = async () => {
    if (!confirm("Are you sure you want to delete the current analysis?")) return
    try {
      await api.delete(`/api/v1/workspaces/${workspaceId}/analysis/current`)
      setAnalysis(null)
    } catch (err: any) {
      console.error("Failed to delete analysis", err)
    }
  }

  const toggleFeature = (featureId: string) => {
    const newExpanded = new Set(expandedFeatures)
    if (newExpanded.has(featureId)) {
      newExpanded.delete(featureId)
    } else {
      newExpanded.add(featureId)
    }
    setExpandedFeatures(newExpanded)
  }

  const getStatusBadge = (status: string) => {
    const variants: Record<string, "default" | "success" | "warning" | "destructive"> = {
      IMPLEMENTED: "success",
      PARTIAL: "warning",
      NOT_FOUND: "destructive",
      UNKNOWN: "default",
    }
    return <Badge variant={variants[status] || "default"}>{status}</Badge>
  }

  if (loading) {
    return <div className="p-8">Loading...</div>
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">Feature Analysis</h2>
        <div className="flex gap-2">
          {analysis && (
            <Button variant="outline" onClick={handleDeleteAnalysis}>
              Delete Current Analysis
            </Button>
          )}
          <Button onClick={handleRunAnalysis} disabled={running}>
            {running ? "Running..." : "Run Full Analysis"}
          </Button>
        </div>
      </div>

      {analysis ? (
        <>
          <Card className="mb-6">
            <CardHeader>
              <CardTitle>Analysis Overview</CardTitle>
              <CardDescription>
                Version {analysis.analysis_run.version} - {new Date(analysis.analysis_run.created_at).toLocaleString()}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-5 gap-4">
                <div>
                  <p className="text-sm text-muted-foreground">Total Features</p>
                  <p className="text-2xl font-bold">{analysis.overview.total_features}</p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Implemented</p>
                  <p className="text-2xl font-bold text-green-600">{analysis.overview.implemented}</p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Partial</p>
                  <p className="text-2xl font-bold text-yellow-600">{analysis.overview.partial}</p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Not Found</p>
                  <p className="text-2xl font-bold text-red-600">{analysis.overview.not_found}</p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Unknown</p>
                  <p className="text-2xl font-bold text-gray-600">{analysis.overview.unknown}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Features</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b">
                      <th className="text-left p-2">Feature</th>
                      <th className="text-left p-2">Section</th>
                      <th className="text-left p-2">Priority</th>
                      <th className="text-left p-2">Status</th>
                      <th className="text-left p-2">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {analysis.features.map((feature) => (
                      <tr key={feature.id} className="border-b">
                        <td className="p-2">
                          <button
                            onClick={() => toggleFeature(feature.id)}
                            className="font-medium hover:underline"
                          >
                            {feature.feature_name}
                          </button>
                          {expandedFeatures.has(feature.id) && (
                            <div className="mt-2 text-sm text-muted-foreground space-y-2">
                              {feature.evidence.length > 0 && (
                                <div>
                                  <p className="font-medium">Evidence:</p>
                                  <ul className="list-disc list-inside ml-2">
                                    {feature.evidence.map((ev, idx) => (
                                      <li key={idx}>
                                        <span className="font-mono text-xs">{ev.path}</span>: {ev.summary}
                                      </li>
                                    ))}
                                  </ul>
                                </div>
                              )}
                              {feature.notes && (
                                <div>
                                  <p className="font-medium">Notes:</p>
                                  <p>{feature.notes}</p>
                                </div>
                              )}
                            </div>
                          )}
                        </td>
                        <td className="p-2">{feature.section || "-"}</td>
                        <td className="p-2">{feature.priority || "-"}</td>
                        <td className="p-2">{getStatusBadge(feature.status)}</td>
                        <td className="p-2">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => handleRerunFeature(feature.feature_id)}
                          >
                            Re-analyze
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </>
      ) : (
        <Card>
          <CardContent className="py-12 text-center">
            <p className="text-muted-foreground mb-4">No analysis found for this workspace.</p>
            <Button onClick={handleRunAnalysis} disabled={running}>
              {running ? "Running..." : "Run First Analysis"}
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

