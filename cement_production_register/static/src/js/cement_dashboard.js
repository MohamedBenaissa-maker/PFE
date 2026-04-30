odoo.define('cement_production_register.dashboard', function (require) {
    "use strict";

    var core   = require('web.core');
    var Widget = require('web.Widget');
    var ajax   = require('web.ajax');

    var QWeb = core.qweb;

    // NVD3 isn't bundled in web.assets_backend in Odoo 11 — graph view loads it
    // lazily. We do the same so the dashboard widget can render Chart.js-style
    // charts without polluting the always-on backend bundle.
    var NVD3_LIBS = {
        jsLibs: [
            '/web/static/lib/nvd3/d3.v3.js',
            '/web/static/lib/nvd3/nv.d3.js',
            '/web/static/src/js/libs/nvd3.js',
        ],
        cssLibs: [
            '/web/static/lib/nvd3/nv.d3.css',
        ],
    };

    var PALETTE = ['#1E40AF', '#3B82F6', '#06B6D4', '#10B981',
                   '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899',
                   '#0EA5E9', '#22C55E', '#D97706', '#DC2626'];

    var CementDashboard = Widget.extend({
        template: 'CementDashboard',
        events: {
            'click .o_cement_refresh':       '_onRefresh',
            'click .o_cement_quick':         '_onQuickAction',
            'click .o_cd_metric[data-drill]':'_onMetricClick',
        },

        init: function (parent, action) {
            this._super.apply(this, arguments);
            this.action = action;
            this.data = null;
        },

        willStart: function () {
            var self = this;
            return $.when(this._super()).then(function () {
                return $.when(
                    ajax.loadLibs(NVD3_LIBS),
                    self._loadData()
                );
            });
        },

        start: function () {
            var self = this;
            return $.when(this._super()).then(function () {
                self._renderTiles();
                // give the DOM a tick so SVGs have measurable size
                setTimeout(function () { self._renderAllCharts(); }, 0);
            });
        },

        // ─── data ─────────────────────────────────────────────────
        _loadData: function () {
            var self = this;
            return this._rpc({
                model: 'cement.dashboard',
                method: 'get_chart_data',
                args: [],
            }).then(function (data) {
                self.data = data || {};
            });
        },

        _renderTiles: function () {
            var tiles = (this.data && this.data.tiles) || {};
            this.$('.kv').each(function () {
                var key = $(this).data('key');
                var v = tiles[key];
                $(this).text(v == null ? 0 : v);
            });
        },

        // ─── charts ───────────────────────────────────────────────
        _renderAllCharts: function () {
            var self = this;
            this.$('.chart_svg').each(function () {
                var name = $(this).data('chart');
                var rows = (self.data && self.data[name]) || [];
                self._renderChart(this, name, rows);
            });
        },

        _renderChart: function (svgEl, name, rows) {
            var self = this;
            if (typeof nv === 'undefined' || typeof d3 === 'undefined') {
                $(svgEl).replaceWith(
                    '<div class="chart_empty">Graphique indisponible (nvd3 manquant)</div>'
                );
                return;
            }
            if (!rows.length) {
                $(svgEl).replaceWith(
                    '<div class="chart_empty"><i class="fa fa-bar-chart"/> Aucune donnee disponible pour la periode</div>'
                );
                return;
            }

            // ─── Drill-down configurations per chart ──────────────
            // Click a bar/slice → opens the relevant model filtered by label
            var drillConfigs = {
                oee_per_line: {
                    name: 'KPI par Équipement (Ligne sélectionnée)',
                    model: 'cement.kpi.equipment',
                    filterField: 'equipment_id.line_id.name',
                },
                silo_levels: {
                    name: 'État du Silo',
                    model: 'cement.silo',
                    filterField: 'name',
                },
                production_by_shift: {
                    name: 'Registres du Poste',
                    model: 'cement.register',
                    filterField: 'shift_type',
                },
                downtime_by_type: {
                    name: 'Événements - Arrêts par Type',
                    model: 'cement.event',
                    baseDomain: [['event_type', '=', 'arret']],
                    filterField: 'stop_type.name',
                },
                events_by_type: {
                    name: 'Événements Machine',
                    model: 'cement.event',
                    filterField: 'event_type',
                },
            };

            switch (name) {
                case 'production_trend':
                    self._lineDoubleAxis(svgEl, rows, self.data.downtime_trend || []);
                    break;
                case 'oee_per_line':
                case 'silo_levels':
                case 'production_by_shift':
                    self._barChart(svgEl, rows, drillConfigs[name]);
                    break;
                case 'downtime_by_type':
                case 'events_by_type':
                    self._pieChart(svgEl, rows, drillConfigs[name]);
                    break;
                default:
                    self._barChart(svgEl, rows);
            }
        },

        _barChart: function (svgEl, rows, drillCfg) {
            var self = this;
            nv.addGraph(function () {
                var chart = nv.models.discreteBarChart()
                    .x(function (d) { return d.label; })
                    .y(function (d) { return d.value; })
                    .showValues(true)
                    .duration(300)
                    .color(PALETTE);
                chart.yAxis.tickFormat(d3.format(',.1f'));
                chart.xAxis.rotateLabels(-25);
                chart.margin({left: 60, bottom: 60, right: 20, top: 10});

                d3.select(svgEl)
                    .datum([{key: 'data', values: rows}])
                    .transition().duration(300)
                    .call(chart);

                if (drillCfg) {
                    chart.discretebar.dispatch.on('elementClick', function (e) {
                        self._drillDown(drillCfg, e.data);
                    });
                    d3.select(svgEl).style('cursor', 'pointer');
                }

                nv.utils.windowResize(chart.update);
                return chart;
            });
        },

        _pieChart: function (svgEl, rows, drillCfg) {
            var self = this;
            nv.addGraph(function () {
                var chart = nv.models.pieChart()
                    .x(function (d) { return d.label; })
                    .y(function (d) { return d.value; })
                    .donut(true)
                    .donutRatio(0.45)
                    .showLabels(true)
                    .labelType('percent')
                    .color(PALETTE);
                chart.margin({left: 10, bottom: 10, right: 10, top: 10});

                d3.select(svgEl)
                    .datum(rows)
                    .transition().duration(300)
                    .call(chart);

                if (drillCfg) {
                    chart.pie.dispatch.on('elementClick', function (e) {
                        self._drillDown(drillCfg, e.data);
                    });
                    d3.select(svgEl).style('cursor', 'pointer');
                }

                nv.utils.windowResize(chart.update);
                return chart;
            });
        },

        // ─── Drill-down helper: opens an act_window with optional filter
        _drillDown: function (cfg, dataPoint) {
            var domain = cfg.baseDomain ? cfg.baseDomain.slice() : [];
            if (cfg.filterField && dataPoint && dataPoint.label) {
                domain.push([cfg.filterField, '=', dataPoint.label]);
            }
            this.do_action({
                type: 'ir.actions.act_window',
                name: cfg.name || 'Détails',
                res_model: cfg.model,
                view_mode: cfg.view_mode || 'tree,form',
                views: cfg.views || [[false, 'list'], [false, 'form']],
                domain: domain,
                target: 'current',
            });
        },

        _onMetricClick: function (ev) {
            ev.preventDefault();
            var $card = $(ev.currentTarget);
            var drill = $card.data('drill');
            if (!drill) return;
            // drill format: "model:field:value" or just an action XML id
            if (drill.indexOf(':') === -1) {
                this.do_action('cement_production_register.' + drill);
                return;
            }
            var parts = drill.split(':');
            var domain = [];
            if (parts[1] && parts[2]) {
                domain.push([parts[1], '=', parts[2] === 'true' ? true : parts[2]]);
            }
            this.do_action({
                type: 'ir.actions.act_window',
                res_model: parts[0],
                view_mode: 'tree,form',
                domain: domain,
                target: 'current',
            });
        },

        _lineDoubleAxis: function (svgEl, productionRows, downtimeRows) {
            var prodSeries = {
                key: 'Production (t)',
                color: '#3B82F6',
                values: productionRows.map(function (d, i) {
                    return {x: i, label: d.label, y: d.value};
                }),
            };
            var downSeries = {
                key: 'Arret (h)',
                color: '#F59E0B',
                values: downtimeRows.map(function (d, i) {
                    return {x: i, label: d.label, y: d.value};
                }),
            };

            nv.addGraph(function () {
                var chart = nv.models.lineChart()
                    .useInteractiveGuideline(true)
                    .duration(300)
                    .showLegend(false)
                    .margin({left: 60, bottom: 50, right: 40, top: 10});

                chart.xAxis
                    .tickFormat(function (i) {
                        return productionRows[i] ? productionRows[i].label : '';
                    });
                chart.yAxis.tickFormat(d3.format(',.1f'));

                d3.select(svgEl)
                    .datum([prodSeries, downSeries])
                    .transition().duration(300)
                    .call(chart);
                nv.utils.windowResize(chart.update);
                return chart;
            });
        },

        // ─── interactions ─────────────────────────────────────────
        _onRefresh: function (ev) {
            ev.preventDefault();
            var self = this;
            this.$('.o_cement_refresh i').addClass('fa-spin');
            this._loadData().then(function () {
                self.$('.chart_svg').each(function () {
                    $(this).empty();
                });
                self._renderTiles();
                self._renderAllCharts();
                self.$('.o_cement_refresh i').removeClass('fa-spin');
            });
        },

        _onQuickAction: function (ev) {
            ev.preventDefault();
            var xmlid = $(ev.currentTarget).data('action');
            this.do_action('cement_production_register.' + xmlid);
        },
    });

    core.action_registry.add('cement_dashboard', CementDashboard);

    return CementDashboard;
});
