'use client'

import { ImageIcon, Film } from 'lucide-react'
import { Skeleton } from '@/components/ui/skeleton'

interface DetectionCanvasProps {
  originalImageUrl: string | null
  annotatedImageUrl: string | null
  annotatedVideoUrl: string | null
  fileType: 'image' | 'video' | null
  isProcessing: boolean
}

export function DetectionCanvas({
  originalImageUrl,
  annotatedImageUrl,
  annotatedVideoUrl,
  fileType,
  isProcessing,
}: DetectionCanvasProps) {
  // Show loading state
  if (isProcessing) {
    return (
      <div className="relative aspect-video w-full overflow-hidden rounded-lg border bg-muted">
        <Skeleton className="h-full w-full" />
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center">
            <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
            <p className="mt-2 text-sm text-muted-foreground">
              {fileType === 'video' ? 'Processing video (this may take a while)...' : 'Running inference...'}
            </p>
          </div>
        </div>
      </div>
    )
  }

  // Show annotated video result if available
  if (annotatedVideoUrl) {
    return (
      <div className="relative aspect-video w-full overflow-hidden rounded-lg border bg-muted">
        <video
          src={annotatedVideoUrl}
          className="h-full w-full object-contain"
          controls
          autoPlay
          loop
        />
      </div>
    )
  }

  // Show annotated image result if available
  if (annotatedImageUrl) {
    return (
      <div className="relative aspect-video w-full overflow-hidden rounded-lg border bg-muted">
        <img
          src={annotatedImageUrl}
          alt="Detection result"
          className="h-full w-full object-contain"
        />
      </div>
    )
  }

  // Show original video preview
  if (originalImageUrl && fileType === 'video') {
    return (
      <div className="relative aspect-video w-full overflow-hidden rounded-lg border bg-muted">
        <video
          src={originalImageUrl}
          className="h-full w-full object-contain opacity-50"
          controls
        />
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
          <p className="text-sm text-muted-foreground bg-background/80 px-3 py-1 rounded">
            Click &quot;Run Inference&quot; to detect objects
          </p>
        </div>
      </div>
    )
  }

  // Show original image preview
  if (originalImageUrl) {
    return (
      <div className="relative aspect-video w-full overflow-hidden rounded-lg border bg-muted">
        <img
          src={originalImageUrl}
          alt="Original"
          className="h-full w-full object-contain opacity-50"
        />
        <div className="absolute inset-0 flex items-center justify-center">
          <p className="text-sm text-muted-foreground">
            Click &quot;Run Inference&quot; to detect objects
          </p>
        </div>
      </div>
    )
  }

  // Empty state
  return (
    <div className="flex aspect-video w-full flex-col items-center justify-center rounded-lg border bg-muted/30">
      <ImageIcon className="h-12 w-12 text-muted-foreground/50" />
      <p className="mt-4 text-sm text-muted-foreground">
        Upload an image or video to see detection results
      </p>
    </div>
  )
}
