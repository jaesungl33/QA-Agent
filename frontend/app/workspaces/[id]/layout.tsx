"use client"

import { useParams, useRouter } from "next/navigation"
import Link from "next/link"
import { Button } from "@/components/ui/button"

export default function WorkspaceLayout({
  children,
}: {
  children: React.ReactNode
}) {
  const params = useParams()
  const router = useRouter()
  const workspaceId = params.id as string

  const handleLogout = () => {
    localStorage.removeItem("token")
    router.push("/login")
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center gap-6">
              <Link href="/workspaces">
                <h1 className="text-xl font-bold">Game QA Workspace</h1>
              </Link>
              <div className="flex gap-2">
                <Link href={`/workspaces/${workspaceId}/upload`}>
                  <Button variant="ghost">Upload</Button>
                </Link>
                <Link href={`/workspaces/${workspaceId}/chat`}>
                  <Button variant="ghost">Chat</Button>
                </Link>
                <Link href={`/workspaces/${workspaceId}/analysis`}>
                  <Button variant="ghost">Analysis</Button>
                </Link>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <Button variant="outline" onClick={handleLogout}>
                Logout
              </Button>
            </div>
          </div>
        </div>
      </nav>
      {children}
    </div>
  )
}

