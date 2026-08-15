import os
from datetime import datetime
from app.dao.order_dao import OrderDAO
from app.dao.user_dao import UserDAO
from app.exceptions.order_exceptions import OrderNotFoundError, OrderValidationError
from app.utils.logger import get_logger


class InvoiceService:

    def __init__(self, order_dao=None, user_dao=None):
        self.order_dao = order_dao or OrderDAO()
        self.user_dao = user_dao or UserDAO()
        self.logger = get_logger("InvoiceService")

    def generate_invoice(self, order_id, user_id=None, output_dir="invoices"):
        """
        Generates a formatted tax invoice text file for an order.
        Validates ownership if user_id is provided.
        Calculates itemized subtotal and 18% GST (CGST 9% + SGST 9%).
        """
        if order_id is None or order_id <= 0:
            raise OrderValidationError("Invalid order ID")

        # 1. Fetch Order
        if user_id:
            order = self.order_dao.get_order_by_id(order_id, user_id)
        else:
            order = self.order_dao.get_order_by_id_admin(order_id)

        if not order:
            raise OrderNotFoundError(f"Order #{order_id} not found or access denied")

        # 2. Fetch Order Items
        items = self.order_dao.get_order_items(order_id) or []
        if not items:
            raise OrderValidationError(f"Order #{order_id} has no associated line items")

        # 3. Fetch Customer
        customer = self.user_dao.get_user_by_id(order["user_id"])
        customer_name = customer["name"] if customer else "Valued Customer"
        customer_email = customer["email"] if customer else "N/A"

        # 4. Compute Tax Breakdown (18% GST total: 9% CGST + 9% SGST)
        total_amount = float(order["total_amount"])
        # Net taxable value = Total / 1.18
        net_taxable = total_amount / 1.18
        total_gst = total_amount - net_taxable
        cgst = total_gst / 2.0
        sgst = total_gst / 2.0

        invoice_number = f"INV-{datetime.now().year}-{order_id:05d}"
        created_date_str = str(order.get("created_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        # 5. Format Printable Invoice
        lines = []
        lines.append("=" * 80)
        lines.append("                         E-COMMERCE TAX INVOICE                         ")
        lines.append("=" * 80)
        lines.append(f"Invoice No   : {invoice_number:<28} Date        : {created_date_str}")
        lines.append(f"Order ID     : #{order['order_id']:<27} Order Status: {order['status']}")
        lines.append(f"Customer Name: {customer_name:<28} Customer ID : {order['user_id']}")
        lines.append(f"Email        : {customer_email}")
        lines.append("-" * 80)
        lines.append(f"{'#':<4} {'ITEM DESCRIPTION':<34} {'QTY':<6} {'UNIT PRICE (₹)':<16} {'SUBTOTAL (₹)':<14}")
        lines.append("-" * 80)

        for idx, it in enumerate(items, start=1):
            p_name = it.get("product_name", f"Product #{it['product_id']}")
            if len(p_name) > 32:
                p_name = p_name[:30] + ".."
            qty = it.get("quantity", 1)
            u_price = float(it.get("unit_price", 0.0))
            subtot = float(it.get("subtotal", qty * u_price))
            lines.append(f"{idx:<4} {p_name:<34} {qty:<6} ₹{u_price:<15.2f} ₹{subtot:<13.2f}")

        lines.append("-" * 80)
        lines.append(f"{'Taxable Amount (Net)':<58} ₹{net_taxable:>15.2f}")
        lines.append(f"{'Central GST (CGST @ 9.0%)':<58} ₹{cgst:>15.2f}")
        lines.append(f"{'State GST (SGST @ 9.0%)':<58} ₹{sgst:>15.2f}")
        lines.append("-" * 80)
        lines.append(f"{'TOTAL INVOICE AMOUNT (INCLUSIVE OF GST)':<58} ₹{total_amount:>15.2f}")
        lines.append("=" * 80)
        lines.append("Payment Mode : CASH ON DELIVERY / PREPAID (AUTHORIZED)")
        lines.append("Thank you for shopping with us! This is a system-generated tax invoice.")
        lines.append("=" * 80)

        invoice_content = "\n".join(lines)

        # 6. Write Invoice to File
        os.makedirs(output_dir, exist_ok=True)
        filename = f"INVOICE_{order_id:05d}.txt"
        file_path = os.path.join(output_dir, filename)

        with open(file_path, mode="w", encoding="utf-8") as f:
            f.write(invoice_content)

        self.logger.info(
            "Tax invoice generated | invoice_no=%s | order_id=%s | path=%s",
            invoice_number,
            order_id,
            file_path
        )

        return {
            "invoice_number": invoice_number,
            "order_id": order_id,
            "filename": filename,
            "file_path": file_path,
            "total_amount": total_amount,
            "net_taxable": net_taxable,
            "cgst": cgst,
            "sgst": sgst,
            "items_count": len(items),
            "invoice_text": invoice_content
        }
