'use client'

import { useCallback } from 'react'
import { AlertCircle } from 'lucide-react'
import { PageHeader } from '@/components/layout'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import {
  FileUpload,
  InferenceControls,
  DetectionCanvas,
  DetectionList,
  InferenceStats,
} from '@/components/inference'
import { useInferenceStore } from '@/lib/store/inference-store'
import { useDetectImage, useDetectImageAnnotated, useDetectVideo, useDetectVideoAnnotated } from '@/lib/hooks'
import type { FrameDetection } from '@/lib/types'

export default function InferencePage() {
  const {
    selectedFile,
    filePreviewUrl,
    fileType,
    confidenceThreshold,
    iouThreshold,
    detectionResult,
    annotatedImageUrl,
    annotatedVideoUrl,
    isProcessing,
    error,
    setSelectedFile,
    setConfidenceThreshold,
    setIouThreshold,
    setDetectionResult,
    setAnnotatedImageUrl,
    setAnnotatedVideoUrl,
    setIsProcessing,
    setError,
    reset,
  } = useInferenceStore()

  const detectImageMutation = useDetectImage()
  const detectImageAnnotatedMutation = useDetectImageAnnotated()
  const detectVideoMutation = useDetectVideo()
  const detectVideoAnnotatedMutation = useDetectVideoAnnotated()

  const handleRunInference = useCallback(async () => {
    if (!selectedFile) return

    setIsProcessing(true)
    setError(null)

    try {
      const params = {
        confidence: confidenceThreshold,
        iou: iouThreshold,
      }

      if (fileType === 'video') {
        // Video inference - run both JSON and annotated video requests in parallel
        const [videoResult, annotatedResult] = await Promise.all([
          detectVideoMutation.mutateAsync({ file: selectedFile, params }),
          detectVideoAnnotatedMutation.mutateAsync({ file: selectedFile, params }),
        ])
        // Aggregate all detections from all frames
        const allDetections = videoResult.frames.flatMap((frame: FrameDetection) => frame.detections)
        // Convert video response to detection result format
        setDetectionResult({
          detections: allDetections,
          inference_time_ms: videoResult.total_inference_time_ms,
          model_name: videoResult.model_name,
          model_format: videoResult.model_format,
          image_width: 0,  // Not applicable for aggregated video results
          image_height: 0,
          confidence_threshold: confidenceThreshold,
          iou_threshold: iouThreshold,
        })
        setAnnotatedImageUrl(null)
        setAnnotatedVideoUrl(annotatedResult.videoUrl)
      } else {
        // Image inference - run both requests in parallel
        const [jsonResult, annotatedResult] = await Promise.all([
          detectImageMutation.mutateAsync({ file: selectedFile, params }),
          detectImageAnnotatedMutation.mutateAsync({ file: selectedFile, params }),
        ])

        setDetectionResult(jsonResult)
        setAnnotatedImageUrl(annotatedResult.imageUrl)
        setAnnotatedVideoUrl(null)
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Inference failed'
      setError(message)
    } finally {
      setIsProcessing(false)
    }
  }, [
    selectedFile,
    fileType,
    confidenceThreshold,
    iouThreshold,
    detectImageMutation,
    detectImageAnnotatedMutation,
    detectVideoMutation,
    detectVideoAnnotatedMutation,
    setDetectionResult,
    setAnnotatedImageUrl,
    setAnnotatedVideoUrl,
    setIsProcessing,
    setError,
  ])

  const canRun = !!selectedFile && (fileType === 'image' || fileType === 'video') && !isProcessing

  return (
    <>
      <PageHeader
        title="Inference"
        description="Upload an image or video to detect bike safety rods"
      />

      {error && (
        <Alert variant="destructive" className="mb-6">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Error</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Left Column - Upload & Controls */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Upload</CardTitle>
              <CardDescription>
                Select an image or video file for detection
              </CardDescription>
            </CardHeader>
            <CardContent>
              <FileUpload
                file={selectedFile}
                previewUrl={filePreviewUrl}
                fileType={fileType}
                onFileSelect={setSelectedFile}
                disabled={isProcessing}
                acceptedTypes="image/*,video/*"
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Parameters</CardTitle>
              <CardDescription>
                Adjust detection thresholds
              </CardDescription>
            </CardHeader>
            <CardContent>
              <InferenceControls
                confidenceThreshold={confidenceThreshold}
                iouThreshold={iouThreshold}
                onConfidenceChange={setConfidenceThreshold}
                onIouChange={setIouThreshold}
                onRunInference={handleRunInference}
                onReset={reset}
                isProcessing={isProcessing}
                canRun={canRun}
              />
            </CardContent>
          </Card>
        </div>

        {/* Middle Column - Detection Canvas */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Detection Result</CardTitle>
              <CardDescription>
                {detectionResult
                  ? `${detectionResult.detections.length} object(s) detected`
                  : 'Results will appear here after inference'}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <DetectionCanvas
                originalImageUrl={filePreviewUrl}
                annotatedImageUrl={annotatedImageUrl}
                annotatedVideoUrl={annotatedVideoUrl}
                fileType={fileType}
                isProcessing={isProcessing}
              />
            </CardContent>
          </Card>

          {/* Stats Row */}
          <InferenceStats result={detectionResult} />

          {/* Detections List */}
          {detectionResult && (
            <Card>
              <CardHeader>
                <CardTitle>Detections</CardTitle>
                <CardDescription>
                  Individual detection details with confidence scores
                </CardDescription>
              </CardHeader>
              <CardContent>
                <DetectionList detections={detectionResult.detections} />
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </>
  )
}
