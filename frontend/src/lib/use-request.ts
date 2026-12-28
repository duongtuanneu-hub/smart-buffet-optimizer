import { useCallback, useEffect, useRef, useState } from "react";

interface State<T> {
  key: string;
  scope: string;
  data?: T;
  error?: unknown;
}

export interface Request<T> {
  /** The newest answer of the current scope. While `updating`, it belongs to earlier inputs. */
  data: T | undefined;
  error: unknown;
  updating: boolean;
  retry: () => void;
}

/**
 * Keeps one answer for the newest inputs.
 *
 * - A new `key` aborts the request in flight, and a late answer is dropped even if it arrives.
 * - Within a `scope` the previous answer stays visible, so a slider does not flicker.
 * - Another `scope` (allergies, avoided dishes, menu) hides it at once: an old menu must never
 *   stand next to new allergies.
 */
export function useRequest<T>(
  key: string | null,
  scope: string,
  load: (signal: AbortSignal) => Promise<T>,
  delay = 0,
): Request<T> {
  const [state, setState] = useState<State<T> | null>(null);
  const [attempt, setAttempt] = useState(0);
  const latest = useRef(load);
  latest.current = load;

  useEffect(() => {
    if (key === null) return;
    const controller = new AbortController();
    const timer = window.setTimeout(() => {
      latest.current(controller.signal).then(
        (data) => {
          if (!controller.signal.aborted) setState({ key, scope, data });
        },
        (error: unknown) => {
          if (!controller.signal.aborted) setState({ key, scope, error });
        },
      );
    }, delay);
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [key, scope, delay, attempt]);

  const retry = useCallback(() => {
    setState(null);
    setAttempt((n) => n + 1);
  }, []);

  const mine = key !== null && state?.scope === scope ? state : null;
  const settled = mine?.key === key;
  return {
    data: mine?.data,
    error: settled ? mine?.error : undefined,
    updating: key !== null && !settled,
    retry,
  };
}
