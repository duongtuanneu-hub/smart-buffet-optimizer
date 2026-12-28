import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["src/api/schema.d.ts", "playwright-report", "test-results"] },
  ...tseslint.configs.strict,
  {
    plugins: { "react-hooks": reactHooks },
    rules: {
      ...reactHooks.configs.recommended.rules,
      // Health data must never reach a store that outlives the page (D-56).
      "no-restricted-globals": ["error", "sessionStorage", "indexedDB"],
      "no-console": "error",
    },
  },
);
