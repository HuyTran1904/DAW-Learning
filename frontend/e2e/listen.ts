import { expect, type Page } from "@playwright/test";
export async function listen(page: Page) {
  for (const name of ["A", "B", "X"]) {
    const button = page.getByRole("button", {
      name: "Nghe " + name,
      exact: true,
    });
    if (!(await button.innerText()).includes("✓")) await button.click();
    await expect(button).toContainText("✓");
  }
  await expect(page.getByText("X giống A", { exact: true })).toBeEnabled();
}
