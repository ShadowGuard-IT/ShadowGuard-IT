import tkinter as tk
from tkinter import messagebox, scrolledtext
import httpx
import asyncio
import os
from agent.config import API_URL, AGENT_TOKEN, EMPLOYEE_NAME, DEPARTMENT

class PopupHandler:
    """Handle employee pop-up notifications"""
    
    @staticmethod
    def show_blocked_notification(domain: str, reason: str, recommendations: list):
        """Show blocked service notification with recommendations"""
        root = tk.Tk()
        root.title("⛔ Access Blocked - ShadowGuard")
        root.geometry("500x450")
        root.configure(bg="#f0f0f0")
        root.attributes('-topmost', True)
        
        # Header
        header = tk.Label(root, text="⛔ Access Blocked", 
                         font=("Arial", 16, "bold"), bg="#f0f0f0", fg="#d32f2f")
        header.pack(pady=10)
        
        # Message
        message = tk.Label(root, text=f"{domain} has been blocked by your company's security policy.",
                          font=("Arial", 10), bg="#f0f0f0", wraplength=450)
        message.pack(pady=5)
        
        reason_label = tk.Label(root, text=f"Reason: {reason}",
                               font=("Arial", 9, "italic"), bg="#f0f0f0", fg="#666")
        reason_label.pack(pady=5)
        
        # Recommendations
        if recommendations:
            rec_label = tk.Label(root, text="🤖 Recommended Alternatives:",
                                font=("Arial", 11, "bold"), bg="#f0f0f0")
            rec_label.pack(pady=10)
            
            rec_frame = tk.Frame(root, bg="#ffffff", relief=tk.RIDGE, borderwidth=2)
            rec_frame.pack(pady=5, padx=20, fill=tk.BOTH, expand=True)
            
            for rec in recommendations[:3]:
                rec_text = f"✅ {rec.get('recommended_service', 'N/A')}\n   {rec.get('cost', 'Contact IT')}"
                rec_item = tk.Label(rec_frame, text=rec_text, font=("Arial", 9),
                                   bg="#ffffff", anchor="w", justify=tk.LEFT)
                rec_item.pack(pady=5, padx=10, anchor="w")
        
        # Contact info
        contact = tk.Label(root, text="Need access? Contact IT: it@company.com",
                          font=("Arial", 9), bg="#f0f0f0", fg="#666")
        contact.pack(pady=10)
        
        # Buttons
        button_frame = tk.Frame(root, bg="#f0f0f0")
        button_frame.pack(pady=10)
        
        ok_btn = tk.Button(button_frame, text="OK", command=root.destroy,
                          bg="#4CAF50", fg="white", font=("Arial", 10, "bold"),
                          padx=20, pady=5)
        ok_btn.pack(side=tk.LEFT, padx=5)
        
        request_btn = tk.Button(button_frame, text="Request Exception",
                               command=lambda: PopupHandler.show_exception_request(root, domain),
                               bg="#2196F3", fg="white", font=("Arial", 10),
                               padx=20, pady=5)
        request_btn.pack(side=tk.LEFT, padx=5)
        
        root.mainloop()
    
    @staticmethod
    def show_exception_request(parent, domain: str):
        """Show exception request dialog"""
        parent.destroy()
        
        request_window = tk.Tk()
        request_window.title("Request Access Exception")
        request_window.geometry("450x350")
        request_window.configure(bg="#f0f0f0")
        request_window.attributes('-topmost', True)
        
        tk.Label(request_window, text="Request Access Exception",
                font=("Arial", 14, "bold"), bg="#f0f0f0").pack(pady=10)
        
        tk.Label(request_window, text=f"Service: {domain}",
                font=("Arial", 10), bg="#f0f0f0").pack(pady=5)
        
        tk.Label(request_window, text="Reason for access:",
                font=("Arial", 10), bg="#f0f0f0").pack(pady=5)
        
        reason_text = scrolledtext.ScrolledText(request_window, height=8, width=50)
        reason_text.pack(pady=10, padx=20)
        
        def submit_request():
            reason = reason_text.get("1.0", tk.END).strip()
            if not reason:
                messagebox.showwarning("Missing Information", "Please provide a reason for access.")
                return
            
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(PopupHandler._send_exception_request(domain, reason))
                loop.close()
                messagebox.showinfo("Success", "Your request has been submitted to your manager for review.")
                request_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to submit request: {e}")
        
        btn_frame = tk.Frame(request_window, bg="#f0f0f0")
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Submit Request", command=submit_request,
                 bg="#4CAF50", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=5).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Cancel", command=request_window.destroy,
                 bg="#757575", fg="white", font=("Arial", 10),
                 padx=20, pady=5).pack(side=tk.LEFT, padx=5)
        
        request_window.mainloop()
    
    @staticmethod
    async def _send_exception_request(domain: str, reason: str):
        """Send exception request to backend"""
        async with httpx.AsyncClient(verify=False, timeout=10.0) as client:
            await client.post(
                f"{API_URL}/api/services/exception-request",
                json={
                    "agent_id": os.getenv("AGENT_ID", "unknown"),
                    "employee_name": EMPLOYEE_NAME,
                    "department": DEPARTMENT,
                    "service_domain": domain,
                    "reason": reason
                },
                headers={"Authorization": f"Bearer {AGENT_TOKEN}"}
            )
    
    @staticmethod
    def show_warning(domain: str, message: str):
        """Show warning notification"""
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        messagebox.showwarning("⚠️ Policy Alert - ShadowGuard",
                              f"You accessed {domain}\n\n{message}\n\nThis activity has been logged and reported to your manager.")
        root.destroy()
    
    @staticmethod
    def show_approved(domain: str):
        """Show approved notification"""
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        messagebox.showinfo("✅ Access Approved - ShadowGuard",
                           f"{domain} is approved for company use.\n\nYou can continue using this service.")
        root.destroy()
