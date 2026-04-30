from datetime import timedelta

from odoo import models, fields, api


class CementDashboard(models.TransientModel):
    """Dashboard backing model — exposes pre-computed KPI tiles and chart
    datasets for the Cimenterie landing page (custom client action)."""

    _name = 'cement.dashboard'
    _description = 'Tableau de Bord KPI Cimenterie'

    today_production = fields.Float(readonly=True)
    today_downtime = fields.Float(readonly=True)
    today_oee = fields.Float(readonly=True)
    today_incidents = fields.Integer(readonly=True)
    active_registers = fields.Integer(readonly=True)
    silos_warning = fields.Integer(readonly=True)
    silos_full = fields.Integer(readonly=True)
    month_production = fields.Float(readonly=True)

    @api.model
    def get_chart_data(self):
        """Single RPC entry point used by the JS dashboard widget.
        Returns: { tiles: {...}, charts: {...} } — a JSON-safe dict."""
        Register = self.env['cement.register']
        Event = self.env['cement.event']
        Silo = self.env['cement.silo']

        today = fields.Date.today()
        today_str = today if isinstance(today, str) else today.strftime('%Y-%m-%d')
        today_date = fields.Date.from_string(today_str)
        month_start_str = today_date.strftime('%Y-%m-01')

        seven_days_ago = today_date - timedelta(days=6)  # inclusive 7-day window
        seven_days_ago_str = seven_days_ago.strftime('%Y-%m-%d')
        thirty_days_ago_str = (today_date - timedelta(days=29)).strftime('%Y-%m-%d')

        # ─── KPI TILES ──────────────────────────────────────────────
        today_regs = Register.search([
            ('date', '=', today_str),
            ('state', 'in', ['completed', 'validated', 'report_generated']),
        ])
        month_regs = Register.search([
            ('date', '>=', month_start_str),
            ('state', 'in', ['completed', 'validated', 'report_generated']),
        ])
        oee_today = [r.oee for r in today_regs if r.oee]

        tiles = {
            'today_production': round(sum(today_regs.mapped('total_production')), 1),
            'today_downtime':   round(sum(today_regs.mapped('total_downtime_hours')), 1),
            'today_oee':        round(sum(oee_today) / len(oee_today), 1) if oee_today else 0.0,
            'today_incidents':  Event.search_count([
                ('event_type', '=', 'arret'),
                ('register_id.date', '=', today_str),
            ]),
            'active_registers': Register.search_count([('state', '=', 'in_progress')]),
            'silos_warning':    Silo.search_count([('state', '=', 'warning')]),
            'silos_full':       Silo.search_count([('state', '=', 'full')]),
            'month_production': round(sum(month_regs.mapped('total_production')), 0),
        }

        # ─── CHART 1 — Production over last 7 days (line) ───────────
        production_by_day = {}
        downtime_by_day = {}
        for offset in range(7):
            day = (seven_days_ago + timedelta(days=offset)).strftime('%Y-%m-%d')
            production_by_day[day] = 0.0
            downtime_by_day[day] = 0.0
        recent_regs = Register.search([
            ('date', '>=', seven_days_ago_str),
            ('date', '<=', today_str),
            ('state', 'in', ['completed', 'validated', 'report_generated']),
        ])
        for r in recent_regs:
            d = r.date if isinstance(r.date, str) else r.date.strftime('%Y-%m-%d')
            if d in production_by_day:
                production_by_day[d] += r.total_production or 0.0
                downtime_by_day[d] += r.total_downtime_hours or 0.0
        prod_series = [
            {'label': k[5:], 'value': round(v, 1)}
            for k, v in sorted(production_by_day.items())
        ]
        down_series = [
            {'label': k[5:], 'value': round(v, 1)}
            for k, v in sorted(downtime_by_day.items())
        ]

        # ─── CHART 2 — OEE per line (bar) ───────────────────────────
        oee_per_line = {}
        for r in recent_regs:
            if not r.line_id or not r.oee:
                continue
            oee_per_line.setdefault(r.line_id.name, []).append(r.oee)
        oee_series = [
            {'label': k, 'value': round(sum(v) / len(v), 1)}
            for k, v in oee_per_line.items()
        ]

        # ─── CHART 3 — Downtime by stop type (donut) ────────────────
        recent_events = Event.search([
            ('register_id.date', '>=', thirty_days_ago_str),
            ('event_type', '=', 'arret'),
            ('stop_type', '!=', False),
        ])
        downtime_by_type = {}
        for ev in recent_events:
            label = ev.stop_type.name or 'Autre'
            downtime_by_type[label] = downtime_by_type.get(label, 0.0) + (ev.duration_hours or 0.0)
        downtime_series = [
            {'label': k, 'value': round(v, 1)}
            for k, v in sorted(downtime_by_type.items(), key=lambda x: -x[1])
        ]

        # ─── CHART 4 — Silos fill levels (bar) ──────────────────────
        silos = Silo.search([('active', '=', True)], order='fill_percentage desc')
        silo_series = [
            {
                'label': s.name,
                'value': round(s.fill_percentage or 0.0, 1),
                'state': s.state,
            }
            for s in silos
        ]

        # ─── CHART 5 — Events by type (pie) ─────────────────────────
        all_recent = Event.search([
            ('register_id.date', '>=', thirty_days_ago_str),
        ])
        event_type_label = dict(Event._fields['event_type'].selection)
        events_by_type = {}
        for ev in all_recent:
            label = event_type_label.get(ev.event_type, ev.event_type or 'N/A')
            events_by_type[label] = events_by_type.get(label, 0) + 1
        events_series = [
            {'label': k, 'value': v}
            for k, v in sorted(events_by_type.items(), key=lambda x: -x[1])
        ]

        # ─── CHART 6 — Production by shift type (multibar) ──────────
        shift_label = dict(Register._fields['shift_type'].selection)
        prod_by_shift = {label: 0.0 for label in shift_label.values()}
        for r in recent_regs:
            label = shift_label.get(r.shift_type)
            if label is not None:
                prod_by_shift[label] += r.total_production or 0.0
        shift_series = [
            {'label': k, 'value': round(v, 1)}
            for k, v in prod_by_shift.items()
        ]

        return {
            'tiles': tiles,
            'production_trend': prod_series,
            'downtime_trend': down_series,
            'oee_per_line': oee_series,
            'downtime_by_type': downtime_series,
            'silo_levels': silo_series,
            'events_by_type': events_series,
            'production_by_shift': shift_series,
        }
