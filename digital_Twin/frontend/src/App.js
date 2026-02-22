/* global chrome */
import { useState, useEffect } from "react"
import Dashboard from "./Dashboard"

export default function App() {
  const [initialCompany, setInitialCompany] = useState("")
  const [shouldAutoRun, setShouldAutoRun] = useState(false)

  useEffect(() => {
    // Check if we're running as a Chrome extension
    if (typeof chrome !== 'undefined' && chrome.storage) {
      chrome.storage.local.get(['digital_twin_data'], (result) => {
        if (result.digital_twin_data) {
          const data = result.digital_twin_data
          if (data.company) {
            setInitialCompany(data.company)
            setShouldAutoRun(true)

            // Clear the storage after reading
            chrome.storage.local.remove(['digital_twin_data'])
          }
        }
      })
    }
  }, [])

  return <Dashboard initialCompany={initialCompany} shouldAutoRun={shouldAutoRun} />
}
