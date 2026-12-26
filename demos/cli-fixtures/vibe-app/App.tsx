export function SplitRentCard() {
  return (
    <section className="rounded-xl bg-slate-50 border border-slate-200 p-6">
      <div className="bg-gradient-to-r from-blue-500 to-indigo-500 text-white p-4 rounded-lg">
        <h2 className="text-lg font-semibold">October Rent Split</h2>
      </div>
      <p className="text-slate-400 mt-3">3 roommates · due on the 1st</p>
      <button className="mt-4 bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded">
        Send Reminder
      </button>
    </section>
  );
}
