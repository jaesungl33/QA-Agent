"use client"

import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import Link from "next/link"
import api from "@/lib/api"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"

export default function WorkspacePage() {
  const params = useParams()
  const workspaceId = params.id as string
  const [workspace, setWorkspace] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadWorkspace()
  }, [])

  const loadWorkspace = async () => {
    try {
      const response = await api.get(`/api/v1/workspaces/${workspaceId}`)
      setWorkspace(response.data)
    } catch (err) {
      console.error("Failed to load workspace", err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="p-8">Loading...</div>
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold mb-2">{workspace?.name}</h1>
        <p className="text-muted-foreground">{workspace?.description || "No description"}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Link href={`/workspaces/${workspaceId}/upload`}>
          <Card className="hover:shadow-lg transition-shadow cursor-pointer">
            <CardHeader>
              <CardTitle>Upload Documents</CardTitle>
              <CardDescription>Upload GDDs, code, or documentation</CardDescription>
            </CardHeader>
          </Card>
        </Link>

        <Link href={`/workspaces/${workspaceId}/chat`}>
          <Card className="hover:shadow-lg transition-shadow cursor-pointer">
            <CardHeader>
              <CardTitle>Chat</CardTitle>
              <CardDescription>Ask questions about your workspace</CardDescription>
            </CardHeader>
          </Card>
        </Link>

        <Link href={`/workspaces/${workspaceId}/analysis`}>
          <Card className="hover:shadow-lg transition-shadow cursor-pointer">
            <CardHeader>
              <CardTitle>Analysis</CardTitle>
              <CardDescription>View feature implementation analysis</CardDescription>
            </CardHeader>
          </Card>
        </Link>
      </div>
    </div>
  )
}

