function scrollToBooking(){
    document.getElementById("booking").scrollIntoView({behavior:"smooth"});
  }
  
  /* Sticky header hide on scroll down, show on scroll up */
  let lastY = window.scrollY;
  const nav = document.getElementById("nav");
  const toTop = document.getElementById("toTop");
  
  window.addEventListener("scroll", () => {
    const y = window.scrollY;
  
    if (y > 10) nav.classList.add("scrolled");
    else nav.classList.remove("scrolled");
  
    if (y > lastY && y > 120) nav.classList.add("hide");
    else nav.classList.remove("hide");
  
    toTop.classList.toggle("show", y > 500);
  
    lastY = y;
  });
  
  toTop.addEventListener("click", () => window.scrollTo({top: 0, behavior: "smooth"}));
  
  /* ✅ FILTER LOGIC */
  const filterBtns = document.querySelectorAll(".chipBtn");
  const serviceCards = document.querySelectorAll(".serviceCard");
  
  filterBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      filterBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
  
      const filter = btn.dataset.filter;
  
      serviceCards.forEach(card => {
        const cat = card.dataset.category;
        const show = (filter === "all" || filter === cat);
        card.classList.toggle("hideCard", !show);
      });
    });
  });
  
  /* Booking with slot blocking + notifications */
  const form = document.getElementById("bookForm");
  const notice = document.getElementById("notice");
  const suggestBox = document.getElementById("suggestBox");
  const ordersBody = document.getElementById("ordersBody");
  
  function showNotice(type, text){
    notice.className = "notice " + type;
    notice.textContent = text;
    notice.style.display = "block";
    setTimeout(() => { notice.style.display = "none"; }, 4500);
  }
  
  function renderSuggestions(list, date){
    if (!list || list.length === 0){
      suggestBox.innerHTML = "";
      return;
    }
  
    suggestBox.innerHTML = `
      <div class="suggestTitle">Next available times on ${date}:</div>
      <div class="suggestBtns">
        ${list.map(t => `<button type="button" class="suggestBtn" data-time="${t}">${t}</button>`).join("")}
      </div>
      <div class="suggestHint">Click any time to auto-fill.</div>
    `;
  
    suggestBox.querySelectorAll(".suggestBtn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.getElementById("time").value = btn.dataset.time;
        showNotice("info", "✅ Time selected. Now confirm booking.");
      });
    });
  }
  
  function addOrderRow(b){
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${b.name}</td>
      <td>${b.phone}</td>
      <td>${b.service}</td>
      <td>${b.date}</td>
      <td>${b.time}</td>
    `;
    ordersBody.prepend(tr);
  }
  
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    suggestBox.innerHTML = "";
  
    const payload = {
      name: document.getElementById("name").value.trim(),
      phone: document.getElementById("phone").value.trim(),
      service: document.getElementById("service").value,
      date: document.getElementById("date").value,
      time: document.getElementById("time").value,
    };
  
    try{
      const res = await fetch("/api/bookings/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": window.CSRF_TOKEN,
        },
        body: JSON.stringify(payload),
      });
  
      const data = await res.json();
  
      if (!res.ok){
        if (res.status === 409){
          showNotice("warn", data.message || "Slot already booked. Choose another.");
          renderSuggestions(data.suggestions, payload.date);
          return;
        }
        showNotice("error", data.message || "Booking failed. Try again.");
        return;
      }
  
      showNotice("success", data.message);
      addOrderRow(data.booking);
      form.reset();
    }catch(err){
      showNotice("error", "Network error. Try again.");
    }
  });