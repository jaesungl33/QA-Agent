"use client"

import { useState, useRef } from "react"
import { useParams } from "next/navigation"
import api from "@/lib/api"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"

export default function UploadPage() {
  const params = useParams()
  const workspaceId = params.id as string
  const [files, setFiles] = useState<File[]>([])
  const [docType, setDocType] = useState("other")
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState("")
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setFiles(Array.from(e.target.files))
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    if (e.dataTransfer.files) {
      setFiles(Array.from(e.dataTransfer.files))
    }
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
  }

  const handleUpload = async () => {
    if (files.length === 0) {
      setMessage("Please select files to upload")
      return
    }

    setUploading(true)
    setMessage("")

    try {
      const formData = new FormData()
      files.forEach((file) => {
        formData.append("files", file)
      })
      formData.append("doc_type", docType)

      const response = await api.post(
        `/api/v1/workspaces/${workspaceId}/documents`,
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      )

      setMessage(`Successfully uploaded ${response.data.documents.length} document(s). Processing...`)
      setFiles([])
      if (fileInputRef.current) {
        fileInputRef.current.value = ""
      }
    } catch (err: any) {
      setMessage(err.response?.data?.detail || "Upload failed")
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <Card>
        <CardHeader>
          <CardTitle>Upload Documents</CardTitle>
          <CardDescription>Upload GDDs, code files, or documentation to your workspace</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="doc-type">Document Type</Label>
            <select
              id="doc-type"
              value={docType}
              onChange={(e) => setDocType(e.target.value)}
              className="w-full px-3 py-2 border rounded-md"
            >
              <option value="gdd">GDD (Game Design Document)</option>
              <option value="code">Code</option>
              <option value="doc">Documentation</option>
              <option value="other">Other</option>
            </select>
          </div>

          <div
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-gray-400 transition-colors"
          >
            <input
              ref={fileInputRef}
              type="file"
              multiple
              onChange={handleFileChange}
              className="hidden"
              id="file-input"
            />
            <label htmlFor="file-input" className="cursor-pointer">
              <p className="text-lg font-medium mb-2">Drop files here or click to select</p>
              <p className="text-sm text-muted-foreground">Multiple files supported</p>
            </label>
          </div>

          {files.length > 0 && (
            <div className="space-y-2">
              <Label>Selected Files</Label>
              <ul className="list-disc list-inside space-y-1">
                {files.map((file, idx) => (
                  <li key={idx} className="text-sm">{file.name}</li>
                ))}
              </ul>
            </div>
          )}

          {message && (
            <div className={`p-3 rounded-md ${message.includes("Success") ? "bg-green-50 text-green-800" : "bg-red-50 text-red-800"}`}>
              {message}
            </div>
          )}

          <Button onClick={handleUpload} disabled={uploading || files.length === 0} className="w-full">
            {uploading ? "Uploading..." : "Upload Files"}
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}

