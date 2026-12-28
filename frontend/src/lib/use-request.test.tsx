import { act, renderHook, waitFor } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { useRequest } from "./use-request";

/** Requests that answer when the test says so, in any order. */
function server() {
  const waiting = new Map<string, { answer: (v: string) => void; fail: (e: Error) => void; signal: AbortSignal }>();
  const load = (key: string) => (signal: AbortSignal) =>
    new Promise<string>((answer, fail) => waiting.set(key, { answer, fail, signal }));
  const get = (key: string) => {
    const found = waiting.get(key);
    if (!found) throw new Error(`nobody asked for ${key}`);
    return found;
  };
  return { load, get };
}

const setup = () => {
  const { load, get } = server();
  const hook = renderHook(
    ({ id, scope }: { id: string | null; scope: string }) =>
      useRequest(id, scope, load(id ?? "none")),
    { initialProps: { id: "1", scope: "no allergy" } as { id: string | null; scope: string } },
  );
  return { get, hook };
};

describe("useRequest", () => {
  it("drops a late answer to old inputs", async () => {
    const { get, hook } = setup();
    await waitFor(() => get("1"));
    hook.rerender({ id: "2", scope: "no allergy" });
    await waitFor(() => get("2"));
    expect(get("1").signal.aborted).toBe(true);
    await act(async () => get("2").answer("new"));
    await act(async () => get("1").answer("old"));
    expect(hook.result.current).toMatchObject({ data: "new", updating: false });
  });

  it("keeps the last answer while a slider moves, and hides it when allergies change", async () => {
    const { get, hook } = setup();
    await waitFor(() => get("1"));
    await act(async () => get("1").answer("first"));
    hook.rerender({ id: "2", scope: "no allergy" });
    expect(hook.result.current).toMatchObject({ data: "first", updating: true });
    hook.rerender({ id: "3", scope: "fish" });
    expect(hook.result.current).toMatchObject({ data: undefined, updating: true });
  });

  it("shows nothing while there is nothing safe to ask", async () => {
    const { get, hook } = setup();
    await waitFor(() => get("1"));
    await act(async () => get("1").answer("first"));
    hook.rerender({ id: null, scope: "no allergy" });
    expect(hook.result.current.data).toBeUndefined();
  });

  it("reports a failure and can try again", async () => {
    const { get, hook } = setup();
    await waitFor(() => get("1"));
    await act(async () => get("1").fail(new Error("down")));
    expect(hook.result.current.error).toBeInstanceOf(Error);
    act(() => hook.result.current.retry());
    await waitFor(() => expect(hook.result.current.updating).toBe(true));
    await waitFor(() => expect(get("1").signal.aborted).toBe(false));
    await act(async () => get("1").answer("back"));
    expect(hook.result.current.data).toBe("back");
  });
});
