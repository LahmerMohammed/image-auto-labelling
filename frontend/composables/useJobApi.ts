import type { JobCreateResponse, JobStatusResponse, LabelResult } from '~/types'

export class ApiError extends Error {
  code: string
  statusCode?: number

  constructor(message: string, code: string, statusCode?: number) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.statusCode = statusCode
  }
}

function getErrorMessage(error: unknown, defaultMessage: string): { message: string; code: string } {
  // Network error - server not running
  if (error instanceof TypeError && (error.message === 'Failed to fetch' || error.message.includes('fetch'))) {
    return {
      message: 'Unable to connect to the server. Please make sure the backend is running on port 5000.',
      code: 'CONNECTION_ERROR'
    }
  }

  // Already an ApiError
  if (error instanceof ApiError) {
    return { message: error.message, code: error.code }
  }

  // Generic error
  if (error instanceof Error) {
    return { message: error.message || defaultMessage, code: 'UNKNOWN_ERROR' }
  }

  return { message: defaultMessage, code: 'UNKNOWN_ERROR' }
}

async function handleResponse<T>(response: Response, defaultError: string): Promise<T> {
  if (!response.ok) {
    let errorMessage = defaultError
    let errorCode = 'API_ERROR'

    // Handle different HTTP status codes
    switch (response.status) {
      case 400:
        errorCode = 'BAD_REQUEST'
        break
      case 401:
        errorMessage = 'Authentication required. Please check your credentials.'
        errorCode = 'UNAUTHORIZED'
        break
      case 403:
        errorMessage = 'Access denied. You do not have permission to perform this action.'
        errorCode = 'FORBIDDEN'
        break
      case 404:
        errorMessage = 'The requested resource was not found.'
        errorCode = 'NOT_FOUND'
        break
      case 429:
        errorMessage = 'Too many requests. Please wait a moment and try again.'
        errorCode = 'RATE_LIMITED'
        break
      case 500:
        errorMessage = 'Server error. The backend encountered an unexpected problem. Please try again later.'
        errorCode = 'SERVER_ERROR'
        break
      case 502:
        errorMessage = 'Bad gateway. The server is temporarily unavailable.'
        errorCode = 'BAD_GATEWAY'
        break
      case 503:
        errorMessage = 'Service unavailable. The server is temporarily overloaded or under maintenance.'
        errorCode = 'SERVICE_UNAVAILABLE'
        break
      case 504:
        errorMessage = 'Gateway timeout. The server took too long to respond.'
        errorCode = 'GATEWAY_TIMEOUT'
        break
    }

    // Try to get error message from response body
    try {
      const errorData = await response.json()
      if (errorData.error) {
        errorMessage = errorData.error
      }
    } catch {
      // Response body is not JSON, use default message
    }

    throw new ApiError(errorMessage, errorCode, response.status)
  }

  return response.json()
}

export function useJobApi() {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase

  async function createJob(files: File[]): Promise<JobCreateResponse> {
    const formData = new FormData()
    files.forEach((file) => {
      formData.append('files', file)
    })

    try {
      const response = await fetch(`${apiBase}/jobs`, {
        method: 'POST',
        body: formData,
      })

      return handleResponse<JobCreateResponse>(response, 'Failed to upload images')
    } catch (error) {
      const { message, code } = getErrorMessage(error, 'Failed to upload images')
      throw new ApiError(message, code)
    }
  }

  async function runJob(jobId: string): Promise<JobStatusResponse> {
    try {
      const response = await fetch(`${apiBase}/jobs/${jobId}/run`, {
        method: 'POST',
      })

      return handleResponse<JobStatusResponse>(response, 'Failed to start processing')
    } catch (error) {
      const { message, code } = getErrorMessage(error, 'Failed to start processing')
      throw new ApiError(message, code)
    }
  }

  async function cancelJob(jobId: string): Promise<JobStatusResponse> {
    try {
      const response = await fetch(`${apiBase}/jobs/${jobId}/cancel`, {
        method: 'POST',
      })

      return handleResponse<JobStatusResponse>(response, 'Failed to cancel job')
    } catch (error) {
      const { message, code } = getErrorMessage(error, 'Failed to cancel job')
      throw new ApiError(message, code)
    }
  }

  async function getJobStatus(jobId: string): Promise<{ status: JobStatusResponse; csv?: string }> {
    try {
      const response = await fetch(`${apiBase}/jobs/${jobId}`)

      if (!response.ok) {
        let errorMessage = 'Failed to get job status'
        let errorCode = 'API_ERROR'

        switch (response.status) {
          case 404:
            errorMessage = 'Job not found. It may have been deleted or expired.'
            errorCode = 'NOT_FOUND'
            break
          case 500:
            errorMessage = 'Server error while checking job status.'
            errorCode = 'SERVER_ERROR'
            break
        }

        try {
          const errorData = await response.json()
          if (errorData.error) {
            errorMessage = errorData.error
          }
        } catch {
          // Response body is not JSON
        }

        throw new ApiError(errorMessage, errorCode, response.status)
      }

      const contentType = response.headers.get('content-type')

      if (contentType?.includes('text/csv')) {
        const csv = await response.text()
        return {
          status: { job_id: jobId, status: 'completed' },
          csv,
        }
      }

      const status = await response.json()
      return { status }
    } catch (error) {
      if (error instanceof ApiError) {
        throw error
      }
      const { message, code } = getErrorMessage(error, 'Failed to get job status')
      throw new ApiError(message, code)
    }
  }

  function parseCSV(csv: string): LabelResult[] {
    const lines = csv.trim().split('\n')
    if (lines.length < 2) return []

    const results: LabelResult[] = []

    for (let i = 1; i < lines.length; i++) {
      const values = lines[i].split(',')
      if (values.length >= 6) {
        results.push({
          image_id: values[0],
          filename: values[1],
          label: values[2],
          confidence: parseFloat(values[3]),
          width: parseInt(values[4]),
          height: parseInt(values[5]),
        })
      }
    }

    return results
  }

  async function checkHealth(): Promise<{ healthy: boolean; message: string }> {
    try {
      const response = await fetch(`${apiBase}/health`, {
        signal: AbortSignal.timeout(5000) // 5 second timeout
      })

      if (response.ok) {
        return { healthy: true, message: 'Server is running' }
      }

      return {
        healthy: false,
        message: `Server returned status ${response.status}`
      }
    } catch (error) {
      if (error instanceof TypeError && error.message.includes('fetch')) {
        return {
          healthy: false,
          message: 'Cannot connect to server. Make sure the backend is running on port 5000.'
        }
      }
      if (error instanceof DOMException && error.name === 'TimeoutError') {
        return {
          healthy: false,
          message: 'Server connection timed out.'
        }
      }
      return {
        healthy: false,
        message: 'Unknown error checking server health.'
      }
    }
  }

  return {
    createJob,
    runJob,
    cancelJob,
    getJobStatus,
    parseCSV,
    checkHealth,
    ApiError,
  }
}
