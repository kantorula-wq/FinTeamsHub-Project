document.querySelectorAll('[data-copy-phone]').forEach((button) => {
  const status = button.nextElementSibling;
  button.addEventListener('click', async () => {
    status.textContent = '';
    try {
      await navigator.clipboard.writeText(button.dataset.copyPhone);
      status.textContent = 'Номер скопирован';
    } catch {
      status.textContent = 'Не удалось скопировать. Выделите номер вручную.';
    }
  });
});
