import { api, type Booking } from "../lib/api";

export async function downloadPdf(booking: Booking): Promise<void> {
  const blob = await api<Blob>(`/api/bookings/${booking.id}/confirmation.pdf`);
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${booking.reference}.pdf`;
  a.click();
  URL.revokeObjectURL(url);
}
