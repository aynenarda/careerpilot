import { useEffect, useState } from 'react'

function useApi(request) {
  const [state, setState] = useState({ status: 'loading', data: null, error: null })

  useEffect(() => {
    let active = true

    request()
      .then((data) => {
        if (active) setState({ status: 'success', data, error: null })
      })
      .catch((error) => {
        if (active) setState({ status: 'error', data: null, error })
      })

    return () => {
      active = false
    }
  }, [request])

  return state
}

export default useApi
