'use client'

import { useCallback } from 'react'
import { Upload, X, Image as ImageIcon, Film } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils/cn'
import { formatFileSize } from '@/lib/utils/format'

interface FileUploadProps {
  file: File | null
  previewUrl: string | null
  fileType: 'image' | 'video' | null
  onFileSelect: (file: File | null) => void
  disabled?: boolean
  acceptedTypes?: string
}

export function FileUpload({
  file,
  previewUrl,
  fileType,
  onFileSelect,
  disabled = false,
  acceptedTypes = 'image/*,video/*',
}: FileUploadProps) {
  const handleDrop = useCallback(
    (e: React.DragEvent<HTMLDivElement>) => {
      e.preventDefault()
      if (disabled) return

      const droppedFile = e.dataTransfer.files[0]
      if (droppedFile) {
        onFileSelect(droppedFile)
      }
    },
    [disabled, onFileSelect]
  )

  const handleDragOver = useCallback((e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
  }, [])

  const handleFileChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const selectedFile = e.target.files?.[0]
      if (selectedFile) {
        onFileSelect(selectedFile)
      }
    },
    [onFileSelect]
  )

  const handleClear = useCallback(() => {
    onFileSelect(null)
  }, [onFileSelect])

  // Show preview if file is selected
  if (file && previewUrl) {
    return (
      <div className="relative rounded-lg border bg-muted/30">
        <div className="absolute right-2 top-2 z-10">
          <Button
            variant="secondary"
            size="icon"
            onClick={handleClear}
            disabled={disabled}
          >
            <X className="h-4 w-4" />
          </Button>
        </div>

        <div className="p-4">
          {fileType === 'image' ? (
            <div className="relative aspect-video w-full overflow-hidden rounded-md bg-muted">
              <img
                src={previewUrl}
                alt="Preview"
                className="h-full w-full object-contain"
              />
            </div>
          ) : (
            <div className="relative aspect-video w-full overflow-hidden rounded-md bg-muted">
              <video
                src={previewUrl}
                className="h-full w-full object-contain"
                controls
              />
            </div>
          )}

          <div className="mt-3 flex items-center gap-2 text-sm">
            {fileType === 'image' ? (
              <ImageIcon className="h-4 w-4 text-muted-foreground" />
            ) : (
              <Film className="h-4 w-4 text-muted-foreground" />
            )}
            <span className="font-medium truncate">{file.name}</span>
            <span className="text-muted-foreground">
              ({formatFileSize(file.size)})
            </span>
          </div>
        </div>
      </div>
    )
  }

  // Show upload area
  return (
    <div
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      className={cn(
        'relative flex flex-col items-center justify-center rounded-lg border-2 border-dashed p-12 transition-colors',
        disabled
          ? 'cursor-not-allowed opacity-50'
          : 'cursor-pointer hover:border-primary/50 hover:bg-muted/30'
      )}
    >
      <input
        type="file"
        accept={acceptedTypes}
        onChange={handleFileChange}
        disabled={disabled}
        className="absolute inset-0 cursor-pointer opacity-0"
      />

      <Upload className="h-10 w-10 text-muted-foreground" />
      <p className="mt-4 text-sm font-medium">
        Drop a file here or click to upload
      </p>
      <p className="mt-1 text-xs text-muted-foreground">
        Supports images (JPG, PNG) and videos (MP4, AVI)
      </p>
    </div>
  )
}
